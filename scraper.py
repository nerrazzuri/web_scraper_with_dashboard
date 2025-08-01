import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from datetime import datetime
import json
import re
from urllib.parse import urljoin, urlparse
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from typing import List, Dict, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebScraper:
    """Base web scraper class with common functionality"""

    def __init__(self, delay_range=(1, 3)):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.delay_range = delay_range

    def get_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch and parse a web page"""
        try:
            # Random delay to be respectful
            time.sleep(random.uniform(*self.delay_range))

            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            return BeautifulSoup(response.content, 'html.parser')

        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text.strip())

    def extract_price(self, text: str) -> Optional[float]:
        """Extract price from text"""
        if not text:
            return None

        # Remove common currency symbols and clean
        price_text = re.sub(r'[^\d.,]', '', text.replace(',', ''))

        try:
            return float(price_text)
        except ValueError:
            return None


class JobScraper(WebScraper):
    """Scraper for job listings"""

    def scrape_jobs(self, search_term: str, location: str = "", max_pages: int = 3) -> List[Dict]:
        """Scrape job listings (example implementation for a generic job site)"""
        jobs = []

        # This is a template - you'd need to adapt for specific job sites
        for page in range(1, max_pages + 1):
            logger.info(f"Scraping jobs page {page}")

            # Example job data (replace with actual scraping logic)
            sample_jobs = [
                {
                    'title': f'Software Engineer {i}',
                    'company': f'Tech Company {i}',
                    'location': location or f'City {i}',
                    'salary': f'${random.randint(60, 150)}k',
                    'description': f'Job description for position {i}',
                    'date_posted': datetime.now().strftime('%Y-%m-%d'),
                    'url': f'https://example.com/job/{i}'
                }
                for i in range((page - 1) * 10 + 1, page * 10 + 1)
            ]
            jobs.extend(sample_jobs)

        return jobs


class ProductScraper(WebScraper):
    """Scraper for product prices"""

    def scrape_products(self, search_term: str, max_pages: int = 3) -> List[Dict]:
        """Scrape product prices (example implementation)"""
        products = []

        for page in range(1, max_pages + 1):
            logger.info(f"Scraping products page {page}")

            # Example product data (replace with actual scraping logic)
            sample_products = [
                {
                    'name': f'{search_term} Product {i}',
                    'price': round(random.uniform(10.99, 999.99), 2),
                    'rating': round(random.uniform(3.0, 5.0), 1),
                    'reviews': random.randint(10, 1000),
                    'availability': random.choice(['In Stock', 'Out of Stock', 'Limited']),
                    'seller': f'Seller {i}',
                    'date_scraped': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'url': f'https://example.com/product/{i}'
                }
                for i in range((page - 1) * 10 + 1, page * 10 + 1)
            ]
            products.extend(sample_products)

        return products


class RealEstateScraper(WebScraper):
    """Scraper for real estate data"""

    def scrape_properties(self, location: str, property_type: str = "all", max_pages: int = 3) -> List[Dict]:
        """Scrape real estate listings (example implementation)"""
        properties = []

        for page in range(1, max_pages + 1):
            logger.info(f"Scraping real estate page {page}")

            # Example property data (replace with actual scraping logic)
            sample_properties = [
                {
                    'address': f'{i} Main Street, {location}',
                    'price': random.randint(200000, 1000000),
                    'bedrooms': random.randint(1, 5),
                    'bathrooms': random.randint(1, 4),
                    'sqft': random.randint(800, 3000),
                    'property_type': random.choice(['House', 'Condo', 'Townhouse', 'Apartment']),
                    'year_built': random.randint(1950, 2023),
                    'listing_date': datetime.now().strftime('%Y-%m-%d'),
                    'agent': f'Agent {i}',
                    'url': f'https://example.com/property/{i}',
                    'price_per_sqft': 0  # Will calculate below
                }
                for i in range((page - 1) * 10 + 1, page * 10 + 1)
            ]

            # Calculate price per sqft
            for prop in sample_properties:
                if prop['sqft'] > 0:
                    prop['price_per_sqft'] = round(prop['price'] / prop['sqft'], 2)

            properties.extend(sample_properties)

        return properties


class DataManager:
    """Handle data storage and management"""

    @staticmethod
    def save_to_csv(data: List[Dict], filename: str):
        """Save data to CSV file"""
        if not data:
            logger.warning("No data to save")
            return

        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        logger.info(f"Data saved to {filename}")

    @staticmethod
    def load_from_csv(filename: str) -> pd.DataFrame:
        """Load data from CSV file"""
        try:
            return pd.read_csv(filename)
        except FileNotFoundError:
            logger.error(f"File {filename} not found")
            return pd.DataFrame()


def create_dashboard():
    """Create Streamlit dashboard"""

    st.set_page_config(page_title="Web Scraper Dashboard", layout="wide")
    st.title("🕷️ Web Scraper Dashboard")

    # Sidebar for controls
    st.sidebar.header("Scraping Controls")

    scraper_type = st.sidebar.selectbox(
        "Select Scraper Type",
        ["Job Listings", "Product Prices", "Real Estate"]
    )

    # Common parameters
    max_pages = st.sidebar.slider("Max Pages to Scrape", 1, 10, 3)

    if scraper_type == "Job Listings":
        search_term = st.sidebar.text_input("Job Search Term", "python developer")
        location = st.sidebar.text_input("Location", "New York")

        if st.sidebar.button("Scrape Jobs"):
            with st.spinner("Scraping job listings..."):
                scraper = JobScraper()
                jobs = scraper.scrape_jobs(search_term, location, max_pages)

                # Save to CSV
                DataManager.save_to_csv(jobs, "jobs.csv")

                # Display results
                st.success(f"Scraped {len(jobs)} job listings!")
                df = pd.DataFrame(jobs)
                st.dataframe(df)

                # Visualizations
                col1, col2 = st.columns(2)

                with col1:
                    st.subheader("Jobs by Company")
                    company_counts = df['company'].value_counts().head(10)
                    fig = px.bar(x=company_counts.values, y=company_counts.index,
                                 orientation='h', title="Top Companies")
                    st.plotly_chart(fig, use_container_width=True)

                with col2:
                    st.subheader("Jobs by Location")
                    location_counts = df['location'].value_counts().head(10)
                    fig = px.pie(values=location_counts.values, names=location_counts.index,
                                 title="Job Distribution by Location")
                    st.plotly_chart(fig, use_container_width=True)

    elif scraper_type == "Product Prices":
        search_term = st.sidebar.text_input("Product Search Term", "laptop")

        if st.sidebar.button("Scrape Products"):
            with st.spinner("Scraping product prices..."):
                scraper = ProductScraper()
                products = scraper.scrape_products(search_term, max_pages)

                # Save to CSV
                DataManager.save_to_csv(products, "products.csv")

                # Display results
                st.success(f"Scraped {len(products)} products!")
                df = pd.DataFrame(products)
                st.dataframe(df)

                # Visualizations
                col1, col2 = st.columns(2)

                with col1:
                    st.subheader("Price Distribution")
                    fig = px.histogram(df, x='price', bins=20, title="Product Price Distribution")
                    st.plotly_chart(fig, use_container_width=True)

                with col2:
                    st.subheader("Price vs Rating")
                    fig = px.scatter(df, x='rating', y='price', size='reviews',
                                     title="Price vs Rating", hover_data=['name'])
                    st.plotly_chart(fig, use_container_width=True)

                # Price statistics
                st.subheader("Price Statistics")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Average Price", f"${df['price'].mean():.2f}")
                with col2:
                    st.metric("Median Price", f"${df['price'].median():.2f}")
                with col3:
                    st.metric("Min Price", f"${df['price'].min():.2f}")
                with col4:
                    st.metric("Max Price", f"${df['price'].max():.2f}")

    elif scraper_type == "Real Estate":
        location = st.sidebar.text_input("Location", "San Francisco")
        property_type = st.sidebar.selectbox("Property Type", ["all", "house", "condo", "townhouse"])

        if st.sidebar.button("Scrape Properties"):
            with st.spinner("Scraping real estate listings..."):
                scraper = RealEstateScraper()
                properties = scraper.scrape_properties(location, property_type, max_pages)

                # Save to CSV
                DataManager.save_to_csv(properties, "properties.csv")

                # Display results
                st.success(f"Scraped {len(properties)} properties!")
                df = pd.DataFrame(properties)
                st.dataframe(df)

                # Visualizations
                col1, col2 = st.columns(2)

                with col1:
                    st.subheader("Price Distribution")
                    fig = px.histogram(df, x='price', bins=20, title="Property Price Distribution")
                    st.plotly_chart(fig, use_container_width=True)

                with col2:
                    st.subheader("Price by Property Type")
                    fig = px.box(df, x='property_type', y='price', title="Price by Property Type")
                    st.plotly_chart(fig, use_container_width=True)

                # Property statistics
                st.subheader("Property Statistics")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Average Price", f"${df['price'].mean():,.0f}")
                with col2:
                    st.metric("Average Sq Ft", f"{df['sqft'].mean():.0f}")
                with col3:
                    st.metric("Avg Price/Sq Ft", f"${df['price_per_sqft'].mean():.2f}")
                with col4:
                    st.metric("Total Properties", len(df))

                # Additional visualization
                st.subheader("Square Footage vs Price")
                fig = px.scatter(df, x='sqft', y='price', color='property_type',
                                 size='bedrooms', title="Square Footage vs Price",
                                 hover_data=['address', 'bedrooms', 'bathrooms'])
                st.plotly_chart(fig, use_container_width=True)

    # File download section
    st.sidebar.header("Download Data")

    csv_files = ['jobs.csv', 'products.csv', 'properties.csv']
    for csv_file in csv_files:
        try:
            df = pd.read_csv(csv_file)
            csv_data = df.to_csv(index=False)
            st.sidebar.download_button(
                label=f"Download {csv_file}",
                data=csv_data,
                file_name=csv_file,
                mime='text/csv'
            )
        except FileNotFoundError:
            pass


def main():
    """Main function to run the scraper"""

    # Example usage without Streamlit
    print("Web Scraper Example")
    print("=" * 50)

    # Job scraping example
    print("\n1. Scraping Jobs...")
    job_scraper = JobScraper()
    jobs = job_scraper.scrape_jobs("python developer", "San Francisco", 2)
    DataManager.save_to_csv(jobs, "sample_jobs.csv")
    print(f"Scraped {len(jobs)} jobs")

    # Product scraping example
    print("\n2. Scraping Products...")
    product_scraper = ProductScraper()
    products = product_scraper.scrape_products("laptop", 2)
    DataManager.save_to_csv(products, "sample_products.csv")
    print(f"Scraped {len(products)} products")

    # Real estate scraping example
    print("\n3. Scraping Real Estate...")
    re_scraper = RealEstateScraper()
    properties = re_scraper.scrape_properties("New York", "all", 2)
    DataManager.save_to_csv(properties, "sample_properties.csv")
    print(f"Scraped {len(properties)} properties")

    print("\nData saved to CSV files!")
    print("Run 'streamlit run this_file.py' to see the dashboard")


if __name__ == "__main__":
    # Check if running in Streamlit
    try:
        import streamlit as st

        # If we can import streamlit and it's running, show dashboard
        if hasattr(st, 'runtime') and st.runtime.exists():
            create_dashboard()
        else:
            main()
    except ImportError:
        main()