# KanjiCards Bot

KanjiCards is a Telegram bot designed to assist learners in studying Japanese Kanji through interactive flashcards, quizzes, and a personalized dictionary. The system automates content delivery using dynamically generated visuals, audio, and structured data.

---

## Overview

This project focuses on improving Kanji learning by combining:

- Visual memory (generated flashcards)
- Auditory learning (example pronunciation)
- Active recall (quiz system)
- Personalized tracking (user dictionary)

The bot is built using Python and integrates with Telegram's Bot API for interaction.

---

## Features

### 1. Kanji Search
- Users can search any Kanji using:
  ```
  /search <kanji>
  ```
- Returns:
  - Meaning
  - Stroke count
  - Onyomi & Kunyomi readings (Hiragana + Romaji)
  - Example usage
  - Stroke order video
  - Pronunciation audio
- Generates a custom Kanji flashcard image dynamically

---

### 2. Flashcard Generation
- Automatically creates visually structured Kanji cards
- Includes:
  - Character
  - Readings
  - Meaning
  - Example sentence
- Temporary files are cleaned after use

---

### 3. Personal Dictionary
- Users can save Kanji using an inline button
- Stored per user in a database
- Accessible via:
  ```
  /dictionary
  ```

#### Dictionary UI
- Paginated Kanji grid (3 × 4 layout)
- Navigation support (next/previous pages)
- Clickable Kanji → detailed flashcard view

---

### 4. Quiz System
- Start with:
  ```
  /startquiz
  ```

#### Current Mode:
- **Kanji Recognition Quiz**
  - Given a meaning → select correct Kanji
  - Uses Telegram Quiz Polls

#### Planned Extensions:
- Meaning recognition
- Stroke order quizzes

---

### 5. Help Request System
- Users can request admin assistance
- Sends notification to bot owner
- Controlled via inline button interaction

---

### 6. Logging System
- Tracks user activity (e.g., searches, dictionary access)
- Admin command:
  ```
  /logs
  ```
- Displays recent bot activity

---

## Architecture

### Core Components

- **Telegram Handlers**
  - CommandHandler
  - CallbackQueryHandler

- **Helper Functions**
  - Kanji data retrieval
  - Quiz generation logic
  - Image rendering
  - Database operations

- **Database**
  - Stores user-specific Kanji lists
  - Enables dictionary and quiz personalization

---

## Key Functional Modules

- `search()`  
  Handles Kanji lookup and response generation

- `generate_kanji_graphic()`  
  Creates flashcard visuals

- `dictionary_command()`  
  Displays user’s saved Kanji

- `build_kanji_keyboard()`  
  Generates paginated UI

- `quiz_button()`  
  Controls quiz flow

- `add_kanji_to_dictionary()`  
  Stores user-selected Kanji

---

## User Flow

1. User searches a Kanji  
2. Bot returns detailed info + flashcard  
3. User adds Kanji to dictionary  
4. User revisits via `/dictionary`  
5. User practices using quizzes  

---

## Technologies Used

- Python (async programming)
- Telegram Bot API
- MongoDB (user data storage)
- PIL / image generation utilities (for flashcards)

---

## Design Considerations

- **Scalability**: Modular helper functions for easy expansion  
- **User Experience**: Inline buttons + pagination  
- **Automation**: Dynamic content generation (images, quizzes)  
- **Maintainability**: Clear separation of handlers and utilities  

---

## Limitations

- Limited quiz types (currently only recognition)
- Dependency on external Kanji data sources
- UI constrained by Telegram interface

---

## Future Improvements

- More quiz modes (writing, stroke order)
- Spaced repetition system
- Performance analytics per user
- Richer UI elements (if platform allows)

---

## Conclusion

KanjiCards demonstrates how automation, multimedia integration, and interactive design can enhance language learning. The system emphasizes active recall, personalization, and ease of use within the constraints of a messaging platform.

---

## Reference

Source code: :contentReference[oaicite:0]{index=0}