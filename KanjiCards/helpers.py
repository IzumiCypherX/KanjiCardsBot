import os
from PIL import Image, ImageDraw, ImageFont
from KanjiCards import user_collection, LOGGER, kanji_collection
import random

# Testing MongoDB connection and seeding the database with a test user
def seed_db():
    user_collection.insert_one({"_id": 1530197342, "learnt_kanji": []})
    
def get_kanji_req_details(kanji):
        try:
            response = get_kanji(kanji)
            character = kanji
            meanings = response['kanji']['meaning']['english']
            stroke_count = response['kstroke']
            roma_kun_readings = response['kunyomi_search'].pop()
            hira_kun_readings = response['kunyomi_ja_search'].pop()

            roma_on_readings = response['onyomi_search'].pop()
            hira_on_readings = response['onyomi_ja_search'].pop()
            
            strokevideo = response['kanji']['video']['mp4']

            examples = response['examples'][0]['japanese']
            examples_meaning = response['examples'][0]['meaning']['english']

            examples_audio = response['examples'][0]['audio']['mp3']

            return dict(character=character, 
                meanings=meanings, 
                stroke_count=stroke_count, 

                hira_kun_readings=hira_kun_readings, 
                roma_kun_readings=roma_kun_readings, 

                hira_on_readings=hira_on_readings, 
                roma_on_readings=roma_on_readings,

                examples=examples,
                examples_meaning=examples_meaning,
                examples_audio=examples_audio,

                strokevideo=strokevideo)
        except Exception as e:
            LOGGER.error(f"Error fetching details for kanji '{kanji}': {e}")
            return None

def get_kanji(kanji):
    try:
        return kanji_collection.find_one({"ka_utf": kanji})
    except Exception as e:
        LOGGER.error(f"Error fetching kanji '{kanji}': {e}")
        return None

def generate_kanji_graphic(kanji, meaning, strokes, onyomi_h, onyomi_r, 
                           kunyomi_h, kunyomi_r, ex_jp, ex_en, 
                           provider="@JapaneseWithIzumi", output_path="kanji_graphic.png"):
    
    # 1. Canvas
    img_width, img_height = 800, 1000
    background_color = "#F2E9DC"
    card_color = "#FBF7F0"

    # refined text palette
    primary_text = "#2B2B2B"      # main text
    secondary_text = "#6E6259"    # softer supporting text
    muted_text = "#A89F94"        # low emphasis
    accent_color = "#680B0B"      # kanji + highlights
    label_color = "#B08968"       # section labels
    
    img = Image.new('RGB', (img_width, img_height), color=background_color)
    draw = ImageDraw.Draw(img)

    # 2. Fonts
    current_dir = os.path.dirname(os.path.abspath(__file__))
    font_path = os.path.join(current_dir, "NotoSansJP-Bold.ttf") 
    
    try:
        font_kanji = ImageFont.truetype(font_path, 260)
        font_title = ImageFont.truetype(font_path, 34)
        font_body = ImageFont.truetype(font_path, 26)
        font_small = ImageFont.truetype(font_path, 22)
    except IOError:
        print(f"Error: Could not load the font file from {font_path}")
        return None

    # 3. BACK CARD
    draw.rounded_rectangle(
        [(180, 100), (740, 940)],
        radius=35,
        fill="#E8DDCC"
    )

    # 4. FRONT CARD (larger)
    draw.rounded_rectangle(
        [(80, 60), (700, 940)],
        radius=35,
        fill=card_color
    )

    # 5. Kanji (strong focal point)
    draw.text((390, 300), kanji, font=font_kanji, fill=accent_color, anchor="mm")

    # 6. Meaning & Strokes (clear hierarchy)
    draw.text((390, 470), meaning, font=font_title, fill=primary_text, anchor="mm")
    draw.text((390, 510), f"{strokes} strokes", font=font_small, fill=secondary_text, anchor="mm")

    # divider
    draw.line([(180, 560), (600, 560)], fill="#E0D6C8", width=1)

    # 7. Readings
    draw.text((260, 610), "On", font=font_small, fill=label_color, anchor="mm")
    draw.text((260, 650), onyomi_h, font=font_body, fill=primary_text, anchor="mm")
    draw.text((260, 685), onyomi_r, font=font_small, fill=secondary_text, anchor="mm")

    draw.text((520, 610), "Kun", font=font_small, fill=label_color, anchor="mm")
    draw.text((520, 650), kunyomi_h, font=font_body, fill=primary_text, anchor="mm")
    draw.text((520, 685), kunyomi_r, font=font_small, fill=secondary_text, anchor="mm")

    # divider
    draw.line([(180, 730), (600, 730)], fill="#E0D6C8", width=1)

    # 8. Example
    draw.text((390, 780), ex_jp, font=font_body, fill=primary_text, anchor="mm")
    draw.text((390, 820), ex_en, font=font_small, fill=secondary_text, anchor="mm")

    # 9. Footer (least emphasis)
    draw.text((390, 900), provider, font=font_small, fill=muted_text, anchor="mm")

    # 10. Save
    img.save(output_path)
    print(f"Success! Graphic saved as {output_path}")
    
    return output_path

def kanji_graphic_cleanup(file_path):
    """Deletes the generated graphic after use."""
    if os.path.exists(file_path):
        os.remove(file_path)
        print(f"Cleaned up: {file_path}")
    else:
        print(f"File not found for cleanup: {file_path}")

def add_kanji_to_dictionary(user_id, kanji):
    """Adds the newly learnt kanji to the user's mongodb collection, inside the learnt kanji list for that user."""
    user_collection.update_one({"_id": user_id}, {"$addToSet": {"learnt_kanji": kanji}}, upsert=True)

def get_quiz_kanji_list(user_id):
    """Returns a list of kanji that the user has learnt, to be used in the quiz."""
    user_data = user_collection.find_one({"_id": user_id})
    learnt_kanji = user_data.get("learnt_kanji", []) if user_data else []
    
    # randomly select 10 kanji from the learnt kanji list to be used in the quiz
    
    if learnt_kanji:
        selected_kanji = random.sample(learnt_kanji, min(len(learnt_kanji), 5))
    kanji_req_details_list = [get_kanji_req_details(kanji) for kanji in selected_kanji]
    kanji_meaning_dict = {kanji['character']: kanji['meanings'] for kanji in kanji_req_details_list}
    return kanji_meaning_dict

def generate_wrong_options(correct_option, num_options=3):
    """Generates a list of wrong options for the quiz, ensuring they are not the same as the correct option."""
    all_kanji = kanji_collection.distinct("ka_utf")
    all_kanji.remove(correct_option)  # Ensure the correct option is not included
    wrong_options = random.sample(all_kanji, num_options)
    return wrong_options

def generate_random_list(correct_option, all_options, num_options=3):
    """Generates a list of options for the quiz, including the correct option and random wrong options."""
    options = [correct_option] + random.sample([opt for opt in all_options if opt != correct_option], num_options)
    random.shuffle(options)  # Shuffle to randomize the order
    return options

def find_correct_option_index(correct_option, options):
    """Finds the index of the correct option in the list of options."""
    try:
        return options.index(correct_option)
    except ValueError:
        return -1 
    