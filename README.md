# Discord Bot for Career and Job Seeking

## Context
I want to make a bot discord that can give me advice about career and also provide information about job vacancy.
I would like this bot to have 7 commands:
* `!help`: to provide information about all commands available
* `!biodata`: to allow user input their data about name, age, major/school, interest, and expected salary, which this bot will save these informations in a database.
* `!loker`: to list all job vacancies from database, trimmed to the first 10 data only
* `!lokerjurusan`: to list all job vacancies that suit the major of the user.
* `!karir`: to provide an advice about what career path or job the user should have base on the major he/she graduated from.

When command `!loker` or `!lokerjurusan` is called, the output will be a list of job vacancies: the position, the company name, and a button "Lihat detail". If the user click the button "lihat detail", then bot will display the job vacancies in detail within the new chat.
The detail is followed by another button "Lamar sekarang". If the user click this "Lamar sekarang" button, then it will check if the user has input their data via `!biodata` or not. If they have, then it will ask user to upload a CV in pdf format. If user send it, then the bot will check if the file is pdf, and then say "Lamaran Anda sudah dikirim." If not pdf, then the bot will give a warning. Otherwise, the bot will ask user to input their data via `!biodata` first.

## Tech Scope and Level
Please check another directories. These directories like M2L3, M2L4, etc, contains discord bot code. I want to build the bot using python and discord.py and sqlite.

## Update

- 2026-06-27: Implemented career bot. 3 files: `config.py`, `logic.py`, `bot.py`.
- Database schema: `biodata`, `loker`, `lamaran`. Pre-seeded with 10 Indonesian jobs.
- All 5 commands implemented: `!help`, `!biodata`, `!loker`, `!lokerjurusan`, `!karir`.
- Apply flow: loker list → "Lihat detail" (new chat) → "Lamar sekarang" → PDF upload → confirmation/warning.
- CV submissions saved to `cv_submissions/` directory.
- Uses existing M6L3 patterns: DB_Manager class, `make_check`/`ask` helpers, Button subclass views.