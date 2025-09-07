from typing import Any

from aiogram import F, Router, Bot
from aiogram.filters import CommandStart, CommandObject
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.utils.markdown import link
from aiogram.fsm.state import StatesGroup, State

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update, select, or_, column, delete
from sqlalchemy.testing.suite.test_reflection import users

from app.database.models import User, Referral
import app.keyboards as kb

router = Router()

questions = ["Твоя любимая еда?", "Какое занятие тебе ближе всего?", "Место, куда бы ты хотел путешествовать",
             "Какая погода тебе ближе?", "Твоё любимое время года?"]
keyboards = [kb.favorite_food1, kb.hobby2, kb.rest_place3, kb.weather4, kb.season5]

class QuizData(StatesGroup):
    playing_quiz = State()


@router.message(CommandStart())
async def start(message: Message, command: CommandObject, session: AsyncSession, state: FSMContext):
    user_id = message.from_user.id
    user = await session.scalar(select(User).where(User.id == user_id))
    if not user:
        user = User(id= user_id)
        session.add(user)
        await session.commit()
    if command.args:
        option, value = command.args.split("_")
        match option:
            case "s":
                try:
                    friend_id = int(value)
                except ValueError:
                    return
                friend = await session.scalar(select(User).where(User.id == friend_id))
                if not friend:
                    await message.answer("Не нашлось пользователя с таким тестом!")
                    return
                elif friend.answers is None:
                    await message.answer("Пользователь зарегистрирован в нашем боте, но поленился создать тест!")
                    return
                # check_quest = await session.scalar(
                #     select(Referral).where(
                #         or_(
                #             Referral.user_id == user_id,
                #             Referral.referral_id == inviter_id
                #             #Referral.referral_id == user.id
                #         )
                #     )
                # )
                # if check_quest:
                #    print("Что")
                if friend_id == user_id:
                    return await message.answer(
                        text="😁 Прости, но ты не можешь пройти свой же тест",
                        reply_markup=kb.create_test_keyboard(user_id)
                    )
                ref_friend = await session.scalar(select(Referral).where(Referral.referral_id == friend_id,
                                                                         Referral.user_id == message.from_user.id))
                if ref_friend:
                    await message.answer("Ты уже прошел(-ла) тест! Иди нахуй")
                    return
                await state.set_state(QuizData.playing_quiz)
                await state.update_data(cur_friend_id=friend_id, cur_question_index=0)
                await message.answer(questions[0], reply_markup=keyboards[0])
    else:
        print(user.answers)
        if user.answers:
            return await message.answer(
                text="😁 *У вас уже есть готовый тест\.* Сейчас ты сможешь только посмотреть результаты теста или же удалить его\. Учти, что при удалении теста, весь рейтинг сбросится, а ссылка перестанет работать\.\n\n"
                     f"Ссылка на тест: https://t\.me/friend\_quiz\_bot?start\=s\_{user_id}\n\n"
                     "Отправь ссылку на тест своим друзьям или выложи в сториз Instagram",
                reply_markup=kb.create_test_keyboard(user_id),
                parse_mode="MarkdownV2"
            )
        else:
            await message.answer("Ответь на 5 вопросов. Отвечай честно, иначе твои друзья смогут отвечать некоректно")
            await message.answer(questions[0], reply_markup=keyboards[0])
            return await state.set_state(QuizData.playing_quiz)

@router.callback_query(F.data.startswith("confirm"))
async def check_deletion_request(callback: CallbackQuery, session: AsyncSession):
    user_id = callback.data.split("_")[2]
    await callback.message.edit_text("Пожалуйста, подтвердите, что вы точно собираетесь удалить тест",
                                     reply_markup= kb.create_confirmation_keyboard(user_id))


@router.callback_query(F.data.startswith("delete"))
async def remove_field(callback: CallbackQuery, session: AsyncSession):
    tg_id = int(callback.data.split("_")[1])
    await session.execute(
        update(User).where(User.id == tg_id).values(answers='')
    )
    await session.execute(
        delete(Referral).where(Referral.referral_id == tg_id)
    )
    await session.commit()
    await callback.message.edit_text("Успешно удалено ✅\n\n Нажмите /start, чтобы перейти к тесту")


@router.callback_query(QuizData.playing_quiz)
async def quiz_callback(callback: CallbackQuery, session: AsyncSession, state: FSMContext, bot: Bot):
    user_data = await state.get_data()
    cur_question_index = user_data.get("cur_question_index", 0)
    user_answers_string = user_data.get("user_answers_string", "")
    cur_friend_id = user_data.get("cur_friend_id", 0)
    correct_answers_count = user_data.get("correct_answers_count", 0)
    print(user_data, 'ok')

    if cur_friend_id:
        answer = await session.scalar(select(User.answers).where(User.id == cur_friend_id))
        if answer[cur_question_index] == callback.data[0]:
            correct_answers_count += 1
    else:
        user_answers_string += callback.data[0]
    cur_question_index += 1


    await state.update_data(
        cur_question_index= cur_question_index,
        user_answers_string= user_answers_string,
        correct_answers_count= correct_answers_count
    )

    if cur_question_index >= 5:
        if cur_friend_id:
            user_link = link(callback.from_user.first_name, f"tg://user?id={callback.from_user.id}")
            await callback.message.answer(f"Ты отлично знаешь своего братка\n"
                                          f"{correct_answers_count} из 5 правильных ответов\!",
                                          parse_mode="MarkdownV2")

            await bot.send_message(
                chat_id=cur_friend_id,
                text=f"Твой тест прошла {user_link}\!\n"
                     f"{correct_answers_count} из 5 правильных ответов\!",
                parse_mode="MarkdownV2"
            )
            ref_friend = await session.scalar(select(Referral).where(Referral.referral_id == cur_friend_id,
                                                                     Referral.user_id == callback.from_user.id))
            if not ref_friend:
                session.add(Referral(referral_id= cur_friend_id, user_id=callback.from_user.id))
                await session.commit()
            else:
                print("норм")
        else:
            await callback.message.answer(f"Отлично! Вот твоя ссылка - https://t.me/friend_quiz_bot?start=s_{callback.from_user.id}", reply_markup=kb.create_test_keyboard(callback.from_user.id))
            await session.execute(
                update(User).where(User.id == callback.from_user.id).values(
                    answers= user_answers_string
                )
            )
            await session.commit()
        await state.clear()
    else:
        await send_next_question(cur_question_index, callback.message)

@router.callback_query(F.data.startswith("back"))
async def back_to_main(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.message.edit_text(
        text="😁 *У вас уже есть готовый тест\.* Сейчас ты сможешь только посмотреть результаты теста или же удалить его\. Учти, что при удалении теста, весь рейтинг сбросится, а ссылка перестанет работать\.\n\n"
                f"Ссылка на тест: https://t\.me/friend\_quiz\_bot?start\=s\_{user_id}\n\n"
                "Отправь ссылку на тест своим друзьям или выложи в сториз Instagram",
        reply_markup=kb.create_test_keyboard(user_id),
        parse_mode="MarkdownV2")

async def send_next_question(q_index: int, message: Message) -> None:
    await message.edit_text(questions[q_index], reply_markup=keyboards[q_index])