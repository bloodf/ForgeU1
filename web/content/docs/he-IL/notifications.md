---
title: "התראות דחיפה"
---

# התראות דחיפה {#push-notifications}

התראות על הדפסה, התקדמות, שגיאות ופילמנט, עם תמונות מהמצלמה. אפשר לשלוח אותן דרך ntfy,‏ Pushover,‏ Gotify,‏ Telegram,‏ Discord, דוא״ל או webhook. אפשר לערוך את הטקסט והתמונה בכל התראה ולהוסיף התראות משלכם.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="הודעת סיום הדפסה ביישום ntfy עם תמונה שצולמה לפני שהמדפסת עברה למצב חניה">

*התראה על סיום הדפסה*

[pushraker](https://github.com/noon92/pushraker) מובנה בקושחה, אך שולח התראות רק לאחר ההגדרה. פתחו את **התראות דחיפה** ברשימת הקישורים שבראש [הגדרות הקושחה](firmware_config.md) (`http://<printer>/notifications/`).

<img src="screenshots/pushraker-editor.png" alt="עורך ההודעה על תחילת הדפסה, עם כותרת, תוכן, ערכים זמינים לשילוב בהם, תמונה ותצוגה מקדימה">

*עורך תבניות ההתראה*

<img src="screenshots/pushraker-email.png" width="600" alt="הודעת דוא״ל על מחסור בפילמנט, עם פירוט הסלילים וסדר השימוש בהם במדפסת">

*התראה בדוא״ל על מחסור בפילמנט*

## בעיות מוכרות {#known-issues}

1. תקלה (עד `pushraker` 0.4.7): אם הדוא״ל הוא יעד ההתראות היחיד שהופעל, ממשק ההגדרות מסרב לשמור.\
   מעקף: הפעילו התראות דחיפה תחת `Push`, הוסיפו שרת `ntfy` פיקטיבי כמו `https://example.invalid` או לחצו על `Use public server`. לאחר מכן כבו את התראות הדחיפה ולחצו על שמירה. לא תישלח התראה דרך ntfy. הדבר אומת ביומנים.

## תיעוד pushraker {#pushraker-documentation}

- [הגדרה](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [בחירת שירות](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [עריכת התראות](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [התראות מותאמות אישית](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [פתרון בעיות](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [המדריך המלא](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

לשאלות ורעיונות, פנו ל[ערוץ pushraker](https://discord.com/channels/1086575708903571536/1561488591228510308) ב־Discord של Snapmaker.
