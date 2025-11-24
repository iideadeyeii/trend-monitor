"""
Research Report Tool (Async) - AutoGen 0.5.7

Fetch academic papers from arXiv and PubMed, then save as research reports.
Converted from synchronous ResearchReportSkill to async tool format.
"""

import aiohttp
import xml.etree.ElementTree as ET
from typing import Annotated, List, Dict, Optional
import json
import os
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# API endpoints
ARXIV_API = "http://export.arxiv.org/api/query"
PUBMED_SEARCH_API = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_FETCH_API = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


async def fetch_arxiv_papers(
    query: Annotated[str, "Search query for arXiv papers"],
    max_results: Annotated[int, "Maximum number of results"] = 5
) -> str:
    """
    Fetch academic papers from arXiv

    Args:
        query: Search query string
        max_results: Maximum number of results (default: 5)

    Returns:
        Formatted list of arXiv papers with title, abstract, and URL

    Example:
        papers = await fetch_arxiv_papers("quantum computing", max_results=10)
    """
    try:
        params = {
            "search_query": query,
            "start": 0,
            "max_results": max_results
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(ARXIV_API, params=params) as response:
                if response.status == 200:
                    content = await response.text()
                    root = ET.fromstring(content)

                    # Parse results
                    results = []
                    for entry in root.findall('{http://www.w3.org/2005/Atom}entry'):
                        title_elem = entry.find('{http://www.w3.org/2005/Atom}title')
                        summary_elem = entry.find('{http://www.w3.org/2005/Atom}summary')
                        id_elem = entry.find('{http://www.w3.org/2005/Atom}id')
                        published_elem = entry.find('{http://www.w3.org/2005/Atom}published')

                        # Extract authors
                        authors = []
                        for author in entry.findall('{http://www.w3.org/2005/Atom}author'):
                            name = author.find('{http://www.w3.org/2005/Atom}name')
                            if name is not None:
                                authors.append(name.text)

                        if title_elem is not None and id_elem is not None:
                            results.append({
                                "title": title_elem.text.strip(),
                                "authors": ", ".join(authors),
                                "abstract": summary_elem.text.strip() if summary_elem is not None else "No abstract",
                                "url": id_elem.text,
                                "published": published_elem.text[:10] if published_elem is not None else "N/A"
                            })

                    if not results:
                        return f"No papers found on arXiv for query: '{query}'"

                    # Format output
                    output = f"📄 Found {len(results)} papers on arXiv for '{query}':\n\n"

                    for i, paper in enumerate(results, 1):
                        abstract = paper['abstract']
                        if len(abstract) > 200:
                            abstract = abstract[:200] + "..."

                        output += f"{i}. **{paper['title']}** ({paper['published']})\n"
                        output += f"   Authors: {paper['authors']}\n"
                        output += f"   Abstract: {abstract}\n"
                        output += f"   URL: {paper['url']}\n\n"

                    logger.info(f"Fetched {len(results)} papers from arXiv")
                    return output.strip()

                else:
                    return f"❌ Error {response.status} from arXiv API"

    except Exception as e:
        logger.error(f"Error fetching arXiv papers: {e}")
        return f"❌ Error: {str(e)}"


async def fetch_pubmed_papers(
    query: Annotated[str, "Search query for PubMed papers"],
    max_results: Annotated[int, "Maximum number of results"] = 5
) -> str:
    """
    Fetch academic papers from PubMed

    Args:
        query: Search query string
        max_results: Maximum number of results (default: 5)

    Returns:
        Formatted list of PubMed papers with title and URL

    Example:
        papers = await fetch_pubmed_papers("CRISPR gene editing", max_results=10)
    """
    try:
        # Step 1: Search for paper IDs
        search_params = {
            "db": "pubmed",
            "term": query,
            "retmode": "json",
            "retmax": max_results
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(PUBMED_SEARCH_API, params=search_params) as response:
                if response.status != 200:
                    return f"❌ Error {response.status} from PubMed search API"

                data = await response.json()
                ids = data.get("esearchresult", {}).get("idlist", [])

                if not ids:
                    return f"No papers found on PubMed for query: '{query}'"

                # Step 2: Fetch paper details
                results = []
                for pubmed_id in ids:
                    fetch_params = {
                        "db": "pubmed",
                        "id": pubmed_id,
                        "retmode": "xml"
                    }

                    async with session.get(PUBMED_FETCH_API, params=fetch_params) as fetch_response:
                        if fetch_response.status == 200:
                            xml_content = await fetch_response.text()
                            try:
                                root = ET.fromstring(xml_content)
                                article = root.find('.//Article')

                                if article is not None:
                                    title_elem = article.find('.//ArticleTitle')
                                    abstract_elem = article.find('.//AbstractText')

                                    # Extract authors
                                    authors = []
                                    for author in article.findall('.//Author'):
                                        lastname = author.find('LastName')
                                        forename = author.find('ForeName')
                                        if lastname is not None:
                                            name = lastname.text
                                            if forename is not None:
                                                name = f"{forename.text} {name}"
                                            authors.append(name)

                                    results.append({
                                        "id": pubmed_id,
                                        "title": title_elem.text if title_elem is not None else f"PubMed Article {pubmed_id}",
                                        "authors": ", ".join(authors[:3]) + (" et al." if len(authors) > 3 else ""),
                                        "abstract": abstract_elem.text if abstract_elem is not None else "No abstract available",
                                        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pubmed_id}/"
                                    })
                            except ET.ParseError:
                                results.append({
                                    "id": pubmed_id,
                                    "title": f"PubMed Article {pubmed_id}",
                                    "authors": "Unknown",
                                    "abstract": "Could not parse article details",
                                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pubmed_id}/"
                                })

                # Format output
                output = f"🔬 Found {len(results)} papers on PubMed for '{query}':\n\n"

                for i, paper in enumerate(results, 1):
                    abstract = paper['abstract']
                    if len(abstract) > 200:
                        abstract = abstract[:200] + "..."

                    output += f"{i}. **{paper['title']}**\n"
                    output += f"   Authors: {paper['authors']}\n"
                    output += f"   Abstract: {abstract}\n"
                    output += f"   URL: {paper['url']}\n\n"

                logger.info(f"Fetched {len(results)} papers from PubMed")
                return output.strip()

    except Exception as e:
        logger.error(f"Error fetching PubMed papers: {e}")
        return f"❌ Error: {str(e)}"


async def save_research_results(
    results: Annotated[List[Dict], "List of research results to save"],
    directory: Annotated[str, "Directory to save results"] = "papers",
    filename: Annotated[str, "Filename for results"] = "results.json"
) -> str:
    """
    Save research results to a JSON file

    Args:
        results: List of research result dictionaries
        directory: Directory to save results (default: "papers")
        filename: Filename for results (default: "results.json")

    Returns:
        Success message with file path

    Example:
        result = await save_research_results(papers, directory="research_output")
    """
    try:
        # Create directory if it doesn't exist
        dir_path = Path(directory)
        dir_path.mkdir(parents=True, exist_ok=True)

        # Save results
        file_path = dir_path / filename
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=4, ensure_ascii=False)

        file_size = file_path.stat().st_size
        file_size_kb = file_size / 1024

        logger.info(f"Saved {len(results)} results to {file_path}")
        return (
            f"✅ Successfully saved {len(results)} research results\n"
            f"   File: {file_path}\n"
            f"   Size: {file_size_kb:.2f} KB"
        )

    except Exception as e:
        logger.error(f"Error saving research results: {e}")
        return f"❌ Error saving results: {str(e)}"
