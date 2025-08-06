# 🏛️ Court Data Fetcher & Mini Dashboard

A mini web app that lets users input a case type, number, and year to fetch case metadata and latest orders/judgments from the **Delhi High Court** website.

---

## 🚀 Features

- 🎯 Form-based input: Case Type, Case Number, Filing Year
- 📦 Scrapes data from Delhi High Court website using Playwright
- 📄 Displays party info, filing date, next hearing, and latest order PDF
- 🗃 Logs every query and result into a SQLite database
- 🔐 Handles CAPTCHA manually to comply with ethical standards

---

## 🧰 Tech Stack

- Python 3
- Flask
- Playwright (Chromium automation)
- SQLite3
- HTML/CSS (basic UI)

---

## 📸 Demo

> A demo video link will go here after recording (e.g., Loom or YouTube)

---

## ⚙️ Setup Instructions

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/court-data-fetcher.git
cd court-data-fetcher
