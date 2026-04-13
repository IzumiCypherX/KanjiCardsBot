
from KanjiCards import *
from KanjiCards.helpers import find_correct_option_index, generate_kanji_graphic, generate_random_list, generate_wrong_options, get_kanji_req_details, get_quiz_kanji_list, kanji_graphic_cleanup, add_kanji_to_dictionary, seed_db

from telegram.ext import CallbackQueryHandler, CommandHandler, CallbackContext
from telegram.constants import ParseMode
from telegram import InlineKeyboardMarkup, InlineKeyboardButton, Update, Poll

START_TEXT = """Hello {}.
This is KanjiCards. 
Welcome to the world of Kanji. This bot aims at providing scenic and informative flashcards for learning Kanji.

To Search for a kanji, send `/search <kanji>` to get details about it.
Commands can be triggered with both /

This bot aims at automation of the uploading process, making life easier.
Made with 💝 by Izumi and Team.

Lead Contributors: 
- Sidhartha Rao (@TheSidharthaRao)
- Paromita Saha (@sahaparomita)
- Alvi Hasin Rahaman (@alvihasin)
"""

DICT_TEXT = """*Requested By: {}*

*Kanji Character*: {}

*Meaning*: {}

*Strokes*: {}

*Onyomi* _(Hiragana)_: {}
*Onyomi* _(Romaji)_: {}

*Kunyomi* _(Hiragana)_: {}
*Kunyomi* _(Romaji)_: {}

*Example*: 
*Japanese*: {}
*Meaning in English*: {}

*Provided By @KanjiCardsBot*
"""

REQ_RESP_TEXT = """*Requested By: {}*

*Kanji Character*: {}

*Meaning*: {}

*Strokes*: {}

*Onyomi* _(Hiragana)_: {}
*Onyomi* _(Romaji)_: {}

*Kunyomi* _(Hiragana)_: {}
*Kunyomi* _(Romaji)_: {}

*Example* _(See Voice Message on How to Pronounce)_: 
*Japanese*: {}
*Meaning in English*: {}

*Provided By @KanjiCardsBot*
"""

KANJI_PER_PAGE = 12
KANJI_PER_ROW = 3

async def start(update: Update, context: CallbackContext):
    await update.effective_message.reply_text(START_TEXT.format(update.effective_user.username),
                                              disable_web_page_preview=True)

async def help(update: Update, context: CallbackContext):
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(text="Request Help", callback_data="askhelp")
        ]
    ])
    await update.effective_message.reply_text("You are opting for personal help from the admins of the bot. \nBe sure you actually need help.\n\nWhat can admins help you with? \nSpeaking, Writing and Overall checking of your Japanese vocabulary.\n\nPress the button below, and admins will send you a personal message soon. Don't spam this, else you may be blacklisted from this service.", reply_markup=kb)

async def askhelpbutton(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    if query.data == "askhelp":
        await query.edit_message_text("Your request for help has been sent to the admins. \nThey will contact you soon. Please wait patiently and don't spam the button.")
        await context.bot.send_message(chat_id=LOG_ID, text=f"Help Asked by {query.from_user.mention_markdown()}, with ID: {query.from_user.id}", parse_mode=ParseMode.MARKDOWN)

async def search(update: Update, context: CallbackContext):
    try:
        # Grab the kanji from the user's message (e.g., "/search 水")
        kanji_req = update.message.text.split()[1]
    except IndexError:
        await update.effective_message.reply_text(
            "There were no arguments passed. \nUSAGE: `/search <kanji>`",
            parse_mode=ParseMode.MARKDOWN
        )
        return

    # Fetch the details
    resp = get_kanji_req_details(kanji_req)
    
    # Format the caption text
    result = REQ_RESP_TEXT.format(
        update.effective_user.first_name,
        resp['character'],
        resp['meanings'],
        resp['stroke_count'], 
        resp['hira_on_readings'], 
        resp['roma_on_readings'],
        resp['hira_kun_readings'], 
        resp['roma_kun_readings'],
        resp['examples'],
        resp['examples_meaning'] 
    )
    
    generated_photo = generate_kanji_graphic(
        kanji=resp['character'],
        meaning=resp['meanings'],
        strokes=resp['stroke_count'],
        onyomi_h=resp['hira_on_readings'],
        onyomi_r=resp['roma_on_readings'],
        kunyomi_h=resp['hira_kun_readings'],
        kunyomi_r=resp['roma_kun_readings'],
        ex_jp=resp['examples'],
        ex_en=resp['examples_meaning'],
        provider="@KanjiCardsBot"
    )
    
    await update.effective_message.reply_video(video=resp["strokevideo"])

    await update.effective_message.reply_voice(voice=resp['examples_audio'])
    
    # IMPORTANT: Open the file in binary read mode ('rb') so Telegram can upload it
    with open(generated_photo, 'rb') as photo_file:
        kb = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(text="Add to Dictionary", callback_data="addtodict")
            ]
        ])
        await update.effective_message.reply_photo(photo=photo_file,  
                                                   caption=result, 
                                                   reply_markup=kb, 
                                                   parse_mode=ParseMode.MARKDOWN)
        
    
    # Log the search
    await context.bot.send_message(
        chat_id=LOG_ID,
        text=f'{update.message.from_user.mention_markdown()} searched for {resp["character"]}',
        parse_mode=ParseMode.MARKDOWN
    )
    kanji_graphic_cleanup(generated_photo)

async def searchbutton(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    addedkb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(text="Added to Dictionary", callback_data="NoneMarkup")
        ]
    ])
    try:
        if query.data == "addtodict":
            kanji_query = query.message.caption.split('\n')[2].split(' ')[-1]
            # seed_db()
            # print(get_kanji(kanji_query))
            add_kanji_to_dictionary(user_id=query.from_user.id, kanji=kanji_query)  # Extract the kanji character from the caption
            await query.edit_message_reply_markup(reply_markup=addedkb)  # Update the button to show "Added to Dictionary"
    except Exception as e:
        print(f"Error occurred: {e}")

async def logs(update: Update, context: CallbackContext):
    if update.effective_user.id != OWNER_ID:
        await update.effective_message.reply_text("You are not authorized to view the logs.")
        return
    log = ""
    with open('log.txt', 'r') as f:
        for line in (f.readlines() [-10:]):
            log = log + line
    await update.effective_message.reply_text(text=log)

async def startquiz(update: Update, context: CallbackContext):
    quizkb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(text="Kanji Recognition Quiz", callback_data="quiz_kanji_recognition"),
            
        ],
        [
            InlineKeyboardButton(text="More Quizzes Soon!", callback_data="None")
        ]
    ])
    await update.effective_message.reply_text("Select the type of quiz you want to take:", reply_markup=quizkb)

async def quiz_button(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    await query.message.delete()
    if query.data == "quiz_kanji_recognition":
        response_list = get_quiz_kanji_list(user_id=query.from_user.id)
        kanji_list = response_list.keys()
        meaning_list = response_list.values()
        
        for i, j in zip(meaning_list, kanji_list):
            options = generate_random_list(j, generate_wrong_options(correct_option=j))
            correct_index = find_correct_option_index(j, options)
            print(options, correct_index)
            await update.effective_message.reply_poll(question=f"What is the correct kanji with the meaning: {i}?", type=Poll.QUIZ, options=options, correct_option_id=correct_index)

    # TODO: Add more quiz types, such as meaning recognition, stroke order quizzes, etc.
    elif query.data == "quiz_meaning_recognition":
        response_list = get_quiz_kanji_list(user_id=query.from_user.id)
        kanji_list = response_list.keys()
        meaning_list = response_list.values()
        for i, j in zip(kanji_list, meaning_list):
            options = generate_random_list(j, generate_wrong_options(correct_option=j))
            correct_index = find_correct_option_index(j, options)
            print(options, correct_index)
            await update.effective_message.reply_poll(question=f"What is the correct meaning of the kanji: {i}?", type=Poll.QUIZ, options=options, correct_option_id=correct_index)

        await query.edit_message_text("Meaning Recognition Quiz coming soon! Stay tuned.")

def chunk_with_padding(lst, size):
    for i in range(0, len(lst), size):
        chunk = lst[i:i + size]
        if len(chunk) < size:
            chunk += [None] * (size - len(chunk))
        yield chunk

def build_kanji_keyboard(kanji_list, page: int):
    total = len(kanji_list)
    total_pages = (total + KANJI_PER_PAGE - 1) // KANJI_PER_PAGE

    # Safety (empty list)
    if total == 0:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("No data", callback_data="noop")]
        ])

    # Clamp page
    page = max(0, min(page, total_pages - 1))

    start = page * KANJI_PER_PAGE
    end = start + KANJI_PER_PAGE
    page_items = kanji_list[start:end]

    keyboard = []

    # Create rows of 3 (with padding)
    for chunk in chunk_with_padding(page_items, KANJI_PER_ROW):
        row = []
        for kanji in chunk:
            if kanji:
                row.append(
                    InlineKeyboardButton(
                        text=kanji,
                        callback_data=f"kanji_{kanji}"
                    )
                )
            else:
                row.append(
                    InlineKeyboardButton("·", callback_data="noop")
                )
        keyboard.append(row)

    # Navigation row
    nav_row = []

    # Left button
    if page > 0:
        nav_row.append(
            InlineKeyboardButton("⬅️", callback_data=f"page_{page-1}")
        )
    else:
        nav_row.append(
            InlineKeyboardButton("·", callback_data="noop")
        )

    # Page indicator
    nav_row.append(
        InlineKeyboardButton(
            f"{page+1}/{total_pages}",
            callback_data="noop"
        )
    )

    # Right button
    if page < total_pages - 1:
        nav_row.append(
            InlineKeyboardButton("➡️", callback_data=f"page_{page+1}")
        )
    else:
        nav_row.append(
            InlineKeyboardButton("·", callback_data="noop")
        )

    keyboard.append(nav_row)

    return InlineKeyboardMarkup(keyboard)

async def get_kanji_list(user_id):
    docs = user_collection.find_one({"_id": user_id})
    return docs["learnt_kanji"]

async def dictionary_command(update: Update, context: CallbackContext):
    kanji_list = await get_kanji_list(update.effective_user.id)

    context.user_data["kanji_list"] = kanji_list
    page = 0

    keyboard = build_kanji_keyboard(kanji_list, page)

    await update.message.reply_text(
        "Select a Kanji:",
        reply_markup=keyboard
    )

async def dictionary_callback(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()

    data = query.data

    # Ignore dummy clicks
    if data == "noop":
        return

    kanji_list = context.user_data.get("kanji_list", [])

    # Pagination
    if data.startswith("page_"):
        page = int(data.split("_")[1])

        keyboard = build_kanji_keyboard(kanji_list, page)

        await query.edit_message_reply_markup(reply_markup=keyboard)
        return

    # Kanji click
    if data.startswith("kanji_"):
        kanji = data.split("_")[1]
        await dictionary_kanji_handler(update, context)
        
async def dictionary_kanji_handler(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()

    data = query.data

    # Only handle kanji clicks
    if not data.startswith("kanji_"):
        return

    kanji_req = data.split("_")[1]

    # Fetch details (same as your search)
    resp = get_kanji_req_details(kanji_req)

    result = REQ_RESP_TEXT.format(
        query.from_user.first_name,
        resp['character'],
        resp['meanings'],
        resp['stroke_count'], 
        resp['hira_on_readings'], 
        resp['roma_on_readings'],
        resp['hira_kun_readings'], 
        resp['roma_kun_readings'],
        resp['examples'],
        resp['examples_meaning'] 
    )

    generated_photo = generate_kanji_graphic(
        kanji=resp['character'],
        meaning=resp['meanings'],
        strokes=resp['stroke_count'],
        onyomi_h=resp['hira_on_readings'],
        onyomi_r=resp['roma_on_readings'],
        kunyomi_h=resp['hira_kun_readings'],
        kunyomi_r=resp['roma_kun_readings'],
        ex_jp=resp['examples'],
        ex_en=resp['examples_meaning'],
        provider="@KanjiCardsBot"
    )

    with open(generated_photo, 'rb') as photo_file:
        await query.message.reply_photo(
            photo=photo_file,
            caption=result,
            parse_mode=ParseMode.MARKDOWN
        )

    # Log
    await context.bot.send_message(
        chat_id=LOG_ID,
        text=f'{query.from_user.mention_markdown()} opened {resp["character"]} from dictionary',
        parse_mode=ParseMode.MARKDOWN
    )

    kanji_graphic_cleanup(generated_photo)

if __name__ == "__main__":
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help))
    app.add_handler(CommandHandler("search", search))
    app.add_handler(CommandHandler("logs", logs))
    app.add_handler(CommandHandler("startquiz", startquiz))
    app.add_handler(CommandHandler("dictionary", dictionary_command))
    app.add_handler(CallbackQueryHandler(dictionary_callback, pattern="^(kanji_|page_|noop)"))
    app.add_handler(CallbackQueryHandler(askhelpbutton, pattern="^askhelp$"))  
    app.add_handler(CallbackQueryHandler(searchbutton, pattern="^addtodict$"))  
    app.add_handler(CallbackQueryHandler(quiz_button, pattern="^quiz_"))  
    app.run_polling()