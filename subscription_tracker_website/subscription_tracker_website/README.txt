# SubTrack — Subscription Renewal & Reminder Tracker

## Run
1. Extract the `subscription_tracker_website` folder.
2. Open `index.html` in a web browser, or open the folder in VS Code and use the Live Server extension.

No Python, Node.js, or database setup is required.

## Features
- Add and manage subscriptions (name, owner, cost, billing cycle, renewal date).
- Dashboard with subscription count, monthly equivalent, annualized spending, and upcoming renewals.
- Configurable renewal reminder window.
- Duplicate-name detection.
- Search and delete subscriptions.
- Export the renewal calendar as CSV.
- Saves data in the browser's localStorage.

## Note
This is a front-end prototype. Data is stored in the browser on the device where it is used; it is not synced across devices or users. Clearing browser storage will remove saved entries.
