============================================================
README.txt – Final Project for Web Development Using Application Frameworks
Project Title: UniSublet Platform
Author: Emily Chang
============================================================

1. Special Virtual Environment
------------------------------------------------------------
This project was developed using the e4_trainor_django_course virtual environment as instructed.

Python version: 3.10
Django version: 5.1.3


2. Application Description
------------------------------------------------------------
Name: UniSublet Platform
Purpose: A web platform to help students sublease and rent apartments within the university community.

User Communities:
- Regular Users: Students who can register, browse listings, post subleases, apply for listings, exchange messages, and leave reviews.
- Admin Users: Can manage all models through Django Admin.

Key features:
- User registration with .edu email verification and activation via email.
- Create/edit/deactivate sublease listings with multiple images.
- Apply for listings with preferred dates and messages.
- Messaging system (with reply threads and notifications).
- Profile customization including photo, university, and bio.
- Leave reviews on listings.
- Notification system for message and application updates.
- Save and unsave listings: Users can save their favorite listings for later.
- Search function: Users can search listings based on title, location, and price.
- Price comparison: Users can compare prices of similar listings.
- ID verification: Users can upload documents to verify their identity (e.g., student ID, university-related proofs) and click to see the uploaded id image.
- Profile Picture Zoom: Users can click on their profile picture or other user's profile picture to view a zoomed-in version for better clarity.
- 🎮 Minesweeper Easter Egg: Click on the profile picture to unlock a hidden Minesweeper game.
    - Left click to reveal tiles. Right click (or two-finger tap) to place flags.
    - Avoid the bombs! The number indicates adjacent bombs.
    - Win by flagging all bombs correctly.
    - Lose by clicking a bomb.
    - You can exit the game by clicking outside the game area.
    - A "Restart" button appears once the game has started.

3. Authentication and Authorization Scheme
------------------------------------------------------------
- Authentication is handled by Django's built-in system with additional .edu email restriction and activation email.
- Permissions:
    - All users must log in to post or apply to listings.
    - Only listing owners can edit/delete their listings or view applications.
    - Users cannot message or review themselves.
    - Superusers have access to full model control via Django Admin.

| User Group       | Permissions                                         |
|------------------|-----------------------------------------------------|
| Anonymous        | View listings only                                  |
| Authenticated    | Post listings, apply, message, review, edit profile |
| Superuser (admin)| Full access via Django Admin                        |

4. User IDs and Passwords
------------------------------------------------------------
For testing purposes, the following accounts are provided:

| Username | Password           | Role            |
|----------|--------------------|-----------------|
| tester   | {iSchoolUI}        | Django superuser|
| Alice    | alice123alice123   | regular user    |
| Amy      | amy123amy123       | regular user    |
| Bob      | bob123bob123       | regular user    |
| David    | david123david123   | regular user    |
| Emily    | emily123emily123   | regular user    |
| Peter    | peter123peter123   | regular user    |

- Tester: This user has been verified by the admin and is a Django superuser with full permissions.
- Bob: This user has uploaded an ID for verification but has not yet been verified by the admin.
- David: Demonstrates how replying messages look like.
- Emily: Saved several listings in the saving page.
- Peter: Sent a message to one of the listings he is interested in.
- Amy: The original settings when account is created.

5. Testing Instructions
------------------------------------------------------------
You may follow these manual testing steps:

1. Visit /register/ to create a new user account using a .edu email.
2. Check the console output for activation link (due to console email backend).
3. Login via /login/ and visit /profile/ to edit your profile, should automatically be logged in though.
4. Create a listing at /listing/new/, attach multiple images.
5. Log in with another user and apply to a listing via /listing/<id>/apply/.
6. Send a message to the listing owner and verify that it appears in /messages/.
7. Listing owner may update application status via /application/<id>/status/update/.
8. Review a listing (not your own) via /listing/<id>/review/.
9. Save a listing: Use /listing/<id>/save/ to save a listing to your favorites.
10. Search listings: Use /search/ with various filters to search listings by title, price, or location.
11. Compare prices: Use /listing/<id>/compare-prices/ to compare prices of listings.
12. Verify ID: Visit /profile/verify/ to upload proof of student ID or other relevant verification documents.
13. Profile Picture Zoom: Click on the profile picture to view it in a larger view for better clarity.
14. View and test notifications at /notifications/.
15. 🎮 Easter Egg: Click your profile picture in the profile page to reveal the Minesweeper game and test its win/lose behavior.

6. Other Relevant Information
------------------------------------------------------------
- Notifications automatically mark themselves as "read" once visited.
- Each message notification links to the specific message thread.
- Only one application per user per listing is allowed (enforced via unique_together constraint).
- Price comparison allows users to view price differences between listings of similar type and location.
- Saved listings: Users can easily save listings that they are interested in and revisit them later.
- ID verification ensures only verified users can make certain changes or access some features.
- Hover Effects: Interactive elements like buttons and listing cards have hover effects for better user experience. For example:
    - Buttons change color when hovered to signal interactivity.
    - Listings highlight with a subtle background color change when hovered, making it easier to click and navigate.
    - Navigation menus also highlight when hovered, improving accessibility.
- Profile Picture Zoom: Clicking on the profile picture will open it in a larger view for better visibility and detail.

7. Django Admin Customizations (Challenge - Optional)
------------------------------------------------------------
Admin customizations:
1. ApplicationAdmin: Inline listing of preferred dates and status for quick access.
2. UserProfileAdmin: Custom list display including university and contact info.
3. MessageAdmin: Filters and search by sender/receiver for better debugging.

These admin customizations made it easier to test application statuses, simulate user messaging, and ensure profile completeness during development.

============================================================
