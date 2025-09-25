#!/usr/bin/env python3.13
"""
OpenRouter Model Tracker
Compatible with Python 3.13+
Fetches and tracks new AI models from OpenRouter API every 6 hours.
"""

import requests
import csv
from datetime import datetime
from typing import List, Dict, Optional
import logging
import json
import schedule
from schedule import every
import time  # For the scheduling loop
from pathlib import Path  # Python 3.13+ friendly path handling

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Model Representation ---
class Model:
    def __init__(self, model_id: str, name: str, url: str, model_type: str, prices: str, date_added: str):
        self.model_id = model_id
        self.name = name
        self.url = url
        self.model_type = model_type
        self.prices = prices
        self.date_added = date_added

    def to_row(self):
        return [self.name, self.url, self.model_type, self.date_added, self.prices, self.model_id]

# --- CSV Management ---
class CSVManager:
    def __init__(self, filename: str):
        self.filename = Path(filename)  # Use pathlib for better cross-platform handling

    def load_models(self) -> Dict[str, Model]:
        models = {}
        if not self.filename.exists():
            logging.info(f"CSV file '{self.filename}' not found. A new one will be created.")
            return models
        try:
            with open(self.filename, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    # Use model_id as unique key for each model (fall back to name + type for backward compatibility)
                    key = row.get('model_id', row['model_name'] + row['type'])
                    models[key] = Model(
                        row.get('model_id', row['model_name'] + row['type']),
                        row['model_name'], row['url'], row['type'], row.get('prices', ''), row['date_added']
                    )
            logging.info(f"Loaded {len(models)} existing models from '{self.filename}'.")
        except Exception as e:
            logging.error(f"Error loading models from CSV '{self.filename}': {e}")
        return models

    def append_models(self, new_models: List[Model]):
        if not new_models:
            logging.info("No new models to append to CSV.")
            return

        file_exists = self.filename.exists() and self.filename.stat().st_size > 0  # Check if file exists and is not empty

        try:
            with open(self.filename, 'a', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                if not file_exists:
                    writer.writerow(['model_name', 'url', 'type', 'date_added', 'prices', 'model_id'])
                    logging.info(f"Created new CSV file '{self.filename}' with headers.")
                for model in new_models:
                    writer.writerow(model.to_row())
            logging.info(f"Appended {len(new_models)} new models to '{self.filename}'.")
        except Exception as e:
            logging.error(f"Error appending models to CSV '{self.filename}': {e}")


# --- Scraper (using API) ---
class OpenRouterScraper:
    API_URL = "https://openrouter.ai/api/v1/models"
    BASE_MODEL_URL = "https://openrouter.ai/models/"  # Base URL for model details pages

    def fetch_models(self, verbose=False) -> List[Model]:
        models = []
        try:
            if verbose:
                logging.info(f"Fetching models from API: {self.API_URL}")
            resp = requests.get(self.API_URL, timeout=15)  # Increased timeout
            resp.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
            data = resp.json()

            for model_data in data.get('data', []):
                model_id = model_data.get('id')
                name = model_data.get('name')
                canonical_slug = model_data.get('canonical_slug')
                created_timestamp = model_data.get('created')

                # Construct URL using canonical_slug if available, otherwise id
                url = self.BASE_MODEL_URL + (canonical_slug if canonical_slug else model_id)

                # Convert Unix timestamp to ISO format
                date_added = datetime.fromtimestamp(created_timestamp).isoformat() if created_timestamp else datetime.utcnow().isoformat()

                # Extract pricing information
                pricing = model_data.get('pricing', {})
                prompt_price = pricing.get('prompt', 'N/A')
                completion_price = pricing.get('completion', 'N/A')
                prices_str = f"Prompt: {prompt_price}, Completion: {completion_price}"

                # For simplicity, we'll set type to "API" as we're fetching from a general API endpoint.
                # TODO: In V2, add logic to categorize as "stealth" or "regular" based on model_id or description
                model_type = "API"

                if name and url and model_id:
                    models.append(Model(model_id, name, url, model_type, prices_str, date_added))
                else:
                    logging.warning(f"Skipping model due to missing name, URL, or model_id: {model_data}")

            if verbose:
                logging.info(f"Successfully fetched {len(models)} models from the API.")
        except requests.exceptions.Timeout:
            logging.error(f"API request timed out after 15 seconds: {self.API_URL}")
        except requests.exceptions.RequestException as e:
            logging.error(f"Error fetching models from API '{self.API_URL}': {e}")
        except json.JSONDecodeError as e:
            logging.error(f"Error decoding JSON response from API '{self.API_URL}': {e}")
        except Exception as e:
            logging.error(f"An unexpected error occurred during API scraping: {e}", exc_info=True)
        return models

# --- Orchestrator ---
class ModelTracker:
    def __init__(self, csv_file: str):
        self.csv_manager = CSVManager(csv_file)
        self.scraper = OpenRouterScraper()

    def run_once(self):
        logging.info("Starting OpenRouter Model Tracker run...")
        existing_models = self.csv_manager.load_models()
        scraped_models = self.scraper.fetch_models(verbose=False)  # Quiet fetch

        new_models = []
        for model in scraped_models:
            # Use model_id as unique key for comparison
            if model.model_id not in existing_models:
                new_models.append(model)
                # Only log if truly new (not already in CSV)
                logging.info(f"New model found: {model.name} ({model.model_type})")

        if new_models:
            self.csv_manager.append_models(new_models)
            logging.info(f"Added {len(new_models)} new models to openrouter_models.csv")
            logging.info(f"Completed run. Found {len(new_models)} new models.")
        else:
            logging.info("No new models found!")

    def schedule_runs(self):
        # Schedule the run every 6 hours
        schedule.every(6).hours.do(self.run_once)
        logging.info("Scheduled model tracking to run every 6 hours.")

        # Run immediately once
        self.run_once()

        # Keep the script running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

if __name__ == "__main__":
    csv_file = "openrouter_models.csv"
    tracker = ModelTracker(csv_file)
    tracker.schedule_runs()

