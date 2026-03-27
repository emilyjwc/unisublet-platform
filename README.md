# UniSublet 🏠

A full-stack sublease platform built with Django, designed to help university students find and post sublease listings within their campus community.

## Demo

📹 [Watch Demo Video](https://www.youtube.com/watch?v=u4vWfF37vWo)

## Features

- **User Authentication** — Registration restricted to `.edu` emails with activation link sent via email
- **Listings** — Create, edit, and deactivate sublease listings with multiple image uploads
- **Applications** — Apply to listings with preferred dates and messages
- **Messaging** — Full messaging system with reply threads and notifications
- **Search** — Search listings by title, location, and price
- **Price Comparison** — Compare prices of similar listings in the same area
- **Save Listings** — Save and revisit favorite listings
- **ID Verification** — Upload student ID or university proof for identity verification
- **Profile Customization** — Photo, university, and bio
- **Notifications** — Real-time notifications for messages and application updates
- **🎮 Easter Egg** — Hidden Minesweeper game accessible from your profile picture

## Tech Stack

- **Backend:** Python 3.10, Django 5.1.3
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Auth:** Django built-in authentication + custom `.edu` email verification

## Getting Started

```bash
# 1. Clone the repo
git clone https://github.com/emilyjwc/unisublet.git
cd unisublet

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install django==5.1.3

# 4. Run migrations
python manage.py migrate

# 5. Start the server
python manage.py runserver
```

Then open `http://127.0.0.1:8000` in your browser.

## Test Accounts

| Username | Password           | Role         |
|----------|--------------------|--------------|
| tester   | {iSchoolUI}        | Superuser    |
| Alice    | alice123alice123   | Regular user |
| Emily    | emily123emily123   | Regular user (has saved listings) |
| Peter    | peter123peter123   | Regular user (has sent messages) |

## Author

Emily Chang — [LinkedIn](https://linkedin.com/in/emilyjwchang) · [Portfolio](https://emilychang.netlify.app)
