from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

favorite_food1 = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Мороженное", callback_data="1_icecream"),
     InlineKeyboardButton(text="Пицца", callback_data="2_pizza")],
    [InlineKeyboardButton(text="Шашлык", callback_data="3_barbecue"),
     InlineKeyboardButton(text="Роллы", callback_data="4_rolls")],
    [InlineKeyboardButton(text="Шоколад", callback_data="5_chocolate"),
     InlineKeyboardButton(text="Пицца", callback_data="6_pizza")]
])

hobby2 = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Чтение книг", callback_data="1_reading"),
     InlineKeyboardButton(text="Спорт и фитнес", callback_data="2_sport")],
    [InlineKeyboardButton(text="Танцы", callback_data="3_dancing"),
     InlineKeyboardButton(text="Компьютерные игры", callback_data="4_games")],
    [InlineKeyboardButton(text="Рисование", callback_data="5_painting"),
     InlineKeyboardButton(text="Музыка и пение", callback_data="6_music")]
])

rest_place3 = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Пляж и море", callback_data="1_beach"),
     InlineKeyboardButton(text="Горы и природа", callback_data="2_culture")],
    [InlineKeyboardButton(text="Парки и дворы", callback_data="3_park"),
     InlineKeyboardButton(text="Музей и театры", callback_data="4_museum")],
    [InlineKeyboardButton(text="Аттракционы", callback_data="5_painting"),
     InlineKeyboardButton(text="Казино", callback_data="6_music")]
])

weather4 = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Солнечная и жаркая", callback_data="1_sunny"),
     InlineKeyboardButton(text="Теплая и облачная", callback_data="2_warm")],
    [InlineKeyboardButton(text="Облачная и прохладная", callback_data="3_cloudy"),
     InlineKeyboardButton(text="Дождливая", callback_data="4_rainy")],
    [InlineKeyboardButton(text="Пасмурная и туманная", callback_data="5_foggy"),
     InlineKeyboardButton(text="Снежная и зимняя", callback_data="6_snowy")]
])

season5 = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Лето", callback_data="1_summer"),
     InlineKeyboardButton(text="Осень", callback_data="2_autumn")],
    [InlineKeyboardButton(text="Зима", callback_data="3_winter"),
     InlineKeyboardButton(text="Весна", callback_data="4_spring")],
    [InlineKeyboardButton(text="Не могу выбрать - мне нравится всё!", callback_data="5_allseasons")]
])

def create_confirmation_keyboard(id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да", callback_data=f"delete_{id}"),
        InlineKeyboardButton(text="Нет", callback_data="back")]
    ])


def create_test_keyboard(id):
    link = f"https://t.me/friend_quiz_bot?start=s_{id}"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Поделится", switch_inline_query=link)],
        [InlineKeyboardButton(text="Результаты", callback_data="get_test_results")],
        [InlineKeyboardButton(text="Удалить", callback_data=f"confirm_deletion_{id}")]
    ])

