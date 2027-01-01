# InclusiveXComputers website

A Flask-powered, mobile-friendly public storefront for InclusiveXComputers. Includes 26 listings imported from the supplied Marketplace export, with supplied prices, local photos and direct listing links.

## Run locally
```bash
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Deploy free on Render
1. Create a GitHub account and a new repository named `inclusivexcomputers`.
2. Upload all files and folders from this project.
3. In Render, choose **New > Web Service**, connect the GitHub repository.
4. Choose the **Free** instance.
5. Build command: `pip install -r requirements.txt`
6. Start command: `gunicorn app:app`
7. Deploy. Render assigns an `onrender.com` address. The exact address is confirmed by Render and may be unavailable if already taken.

## Before publishing
- Confirm the business details and social links.
- Imported products are stored in `data/products.json`; images are in `static/products/`. Update these files when you have a newer complete export.
- The product catalogue intentionally starts empty to avoid advertising unverified stock or prices.
- Render free web services sleep after 15 minutes of inactivity and can take about a minute to wake. Their local filesystem is temporary; don't store orders or important inventory data in local files/SQLite on the free plan.
- This starter is a public storefront, not an admin/inventory management system. Add a persistent database and secure admin login before accepting/storing customer orders.


## Marketplace catalogue import
This build contains 1,717 unique listings from the supplied Facebook Marketplace export, including 1,717 image files and listing links. The export did not contain category metadata, so products are labelled 'Marketplace' in the catalogue. The expected 1,777 total was not fully present in this ZIP (60 listings short).
