SUBSCRIPTION RENEWAL AND REMINDER TRACKER (UPDATED)
===================================================

TECHNOLOGY
- HTML, CSS and JavaScript
- Browser Local Storage (no server or database setup required)

RUN IN VS CODE
1. Extract subscription_tracker_updated.zip.
2. Open the extracted folder in VS Code.
3. Open index.html.
4. Right-click and choose Open with Live Server (if installed), or open
   index.html directly in a browser.

UPDATED FEATURES
1. Billing cycles: monthly, quarterly and annual.
2. Past renewal dates: on save, the app advances the entered date by the
   selected cycle until it reaches today or a future date. A date due today
   remains due today. Month-end dates are clamped safely (for example,
   adding one month to January 31 gives the last valid day of February).
3. Duplicate detection: subscription names are trimmed, lowercased and
   repeated whitespace is collapsed. Owner is normalized the same way.
   A duplicate is a matching normalized name AND matching normalized owner.
   Different owners remain distinct.
4. Owner-wise monthly spending: each subscription's monthly equivalent is
   amount / 1 for monthly, amount / 3 for quarterly, and amount / 12 for annual.
5. Annualized cost is monthly equivalent multiplied by 12.
6. Search, edit, delete, renewal reminders and CSV export.

DATA
- Records are stored in this browser's Local Storage under
  subscriptionTrackerRecords_v2.
- This is a front-end prototype. Browser data is local to the browser profile.
