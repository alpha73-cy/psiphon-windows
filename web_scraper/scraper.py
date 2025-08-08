# Web Scraper
# This script will scrape a website for its HTML, metadata, and images.
import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import datetime

def scrape_website(url):
    """
    Scrapes a website for its HTML, metadata, and images.
    """
    try:
        # Create a unique directory for the scraped content
        domain = urlparse(url).netloc
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        output_dir = f"scraped_{domain}_{timestamp}"
        os.makedirs(output_dir, exist_ok=True)
        print(f"Saving content to {output_dir}/")

        # Fetch the HTML content
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for bad status codes
        html_content = response.text

        # Save the HTML content
        with open(os.path.join(output_dir, "page.html"), "w", encoding="utf-8") as f:
            f.write(html_content)

        # Parse the HTML with BeautifulSoup
        soup = BeautifulSoup(html_content, "html.parser")

        # Extract metadata
        title = soup.title.string if soup.title else "No title found"
        description = soup.find("meta", attrs={"name": "description"})
        description_content = description["content"] if description else "No description found"

        metadata = f"URL: {url}\n"
        metadata += f"Title: {title}\n"
        metadata += f"Description: {description_content}\n"

        # Save metadata
        with open(os.path.join(output_dir, "metadata.txt"), "w", encoding="utf-8") as f:
            f.write(metadata)

        print("Metadata extracted and saved.")

        # Find all image URLs
        img_urls = []
        for img in soup.find_all("img"):
            src = img.get("src")
            if src:
                # Make sure the URL is absolute
                absolute_src = urljoin(url, src)
                img_urls.append(absolute_src)

        print(f"Found {len(img_urls)} images.")

        # Create a directory for images
        images_dir = os.path.join(output_dir, "images")
        os.makedirs(images_dir, exist_ok=True)

        # Download and save images
        for i, img_url in enumerate(img_urls):
            try:
                img_response = requests.get(img_url, stream=True)
                img_response.raise_for_status()

                # Get the image file name
                img_name = os.path.basename(urlparse(img_url).path)
                if not img_name:
                    img_name = f"image_{i+1}.jpg" # Fallback name

                with open(os.path.join(images_dir, img_name), "wb") as f:
                    for chunk in img_response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print(f"Downloaded {img_url}")
            except requests.exceptions.RequestException as e:
                print(f"Could not download {img_url}: {e}")

    except requests.exceptions.RequestException as e:
        print(f"Error fetching the URL: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    # Example usage:
    url_to_scrape = "http://books.toscrape.com/" # A site designed for scraping
    scrape_website(url_to_scrape)
