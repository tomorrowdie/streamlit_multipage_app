# Master Update Plan: Final Polish

## Objective
1.  **Simplify "Amazon Data Process":** Remove the complex "Load 10 Files" feature. Replace it with a tip directing users to the Insights page.
2.  **Maintain "Catalog Insight":** Ensure the "View Bed Pillow Analysis" button works perfectly (using `Week33...csv`).

---

## 1. Amazon Data Process Page (`views/amazon_data_process_h10.py`)
* **Action:** **DELETE** the "Load 'Bed Pillow' Case Study (10 Files)" button and all the complex `FileWrapper` logic associated with loading those raw files.
* **New UI:** Add a clean `st.info` box at the top of the page (above the file uploader):
    * **Icon:** 💡
    * **Text:** "Want to see the final result without uploading files? Go to the **Amazon Catalog Insight** page and click 'View Bed Pillow Market Analysis' to see a full demo."

---

## 2. Amazon Catalog Insight Page (`views/amazon_catalog_insight_h10.py`)
* **Check:** Ensure the "👉 View 'Bed Pillow' Market Analysis" button is still there and working.
* **Logic:** It should load `assets/sample_data/Week33_2025-08-12_combined_updated.csv` and render the dashboard immediately.

---

## 3. Clean Up
* **Code:** Remove any unused imports (like `io` or `FileWrapper`) from `views/amazon_data_process_h10.py` to keep the code clean.