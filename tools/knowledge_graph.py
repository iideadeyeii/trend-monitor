"""
Knowledge Graph Tool (Async) - AutoGen 0.5.7

Query knowledge graphs and triple stores for entity relationships.
Converted from synchronous KnowledgeGraphSkill to async tool format.

Note: rdflib is synchronous, wrapped in async for API consistency.
"""

from typing import Annotated, List, Optional
import logging

logger = logging.getLogger(__name__)

# Check if rdflib is available
try:
    from rdflib import Graph, URIRef, Namespace
    RDFLIB_AVAILABLE = True
except ImportError:
    RDFLIB_AVAILABLE = False
    logger.warning("rdflib not installed. Knowledge graph functionality unavailable.")


async def query_knowledge_graph(
    entity: Annotated[str, "Subject or node URI to query (e.g., 'http://example.org/GeneX')"],
    relation: Annotated[str, "Relationship or predicate URI (e.g., 'http://example.org/encodes')"],
    graph_data: Annotated[Optional[str], "RDF graph data as string (Turtle, N3, or RDF/XML format)"] = None,
    graph_file: Annotated[Optional[str], "Path to RDF file to load"] = None,
    format: Annotated[str, "RDF format: 'turtle', 'xml', 'n3', or 'nt'"] = "turtle"
) -> str:
    """
    Query a knowledge graph to retrieve entities related to a subject via a relationship

    Args:
        entity: The subject/node URI to query
        relation: The relationship/predicate URI to look for
        graph_data: Optional RDF graph data as string
        graph_file: Optional path to RDF file
        format: RDF serialization format (default: "turtle")

    Returns:
        List of related entities matching (entity, relation, ?)

    Example:
        # Query from RDF data string
        rdf_data = '''
        @prefix ex: <http://example.org/> .
        ex:GeneX ex:encodes ex:ProteinY .
        ex:GeneX ex:encodes ex:ProteinZ .
        '''
        result = await query_knowledge_graph(
            "http://example.org/GeneX",
            "http://example.org/encodes",
            graph_data=rdf_data
        )

        # Query from file
        result = await query_knowledge_graph(
            "http://example.org/GeneX",
            "http://example.org/encodes",
            graph_file="knowledge_base.ttl"
        )

    Setup:
        Install: pip install rdflib
    """
    try:
        if not RDFLIB_AVAILABLE:
            return (
                "❌ Error: rdflib library not installed\n"
                "   Install with: pip install rdflib"
            )

        if not graph_data and not graph_file:
            return (
                "❌ Error: Must provide either graph_data or graph_file\n"
                "   Provide RDF data as string or path to RDF file"
            )

        # Create RDF graph
        graph = Graph()

        # Load data
        if graph_data:
            try:
                graph.parse(data=graph_data, format=format)
                logger.info(f"Loaded RDF graph from data string ({format} format)")
            except Exception as e:
                return f"❌ Error parsing RDF data: {str(e)}"
        elif graph_file:
            try:
                graph.parse(graph_file, format=format)
                logger.info(f"Loaded RDF graph from file: {graph_file}")
            except Exception as e:
                return f"❌ Error loading RDF file: {str(e)}"

        # Convert to URIRefs
        entity_uri = URIRef(entity)
        relation_uri = URIRef(relation)

        # Query the graph for matching triples
        results = []
        for _, _, obj in graph.triples((entity_uri, relation_uri, None)):
            results.append(str(obj))

        # Format output
        if results:
            output = (
                f"🔗 Knowledge Graph Query Results\n"
                f"   Subject: {entity}\n"
                f"   Predicate: {relation}\n"
                f"   Matches found: {len(results)}\n\n"
                f"   **Related Entities:**\n"
            )
            for i, obj in enumerate(results, 1):
                output += f"   {i}. {obj}\n"

            logger.info(f"Found {len(results)} related entities")
            return output
        else:
            return (
                f"ℹ️ No Results Found\n"
                f"   Subject: {entity}\n"
                f"   Predicate: {relation}\n"
                f"   No matching triples in the knowledge graph"
            )

    except Exception as e:
        logger.error(f"Error querying knowledge graph: {e}")
        return f"❌ Error: {str(e)}"


async def query_graph_sparql(
    sparql_query: Annotated[str, "SPARQL query string"],
    graph_data: Annotated[Optional[str], "RDF graph data as string"] = None,
    graph_file: Annotated[Optional[str], "Path to RDF file"] = None,
    format: Annotated[str, "RDF format"] = "turtle"
) -> str:
    """
    Execute a SPARQL query against a knowledge graph

    Args:
        sparql_query: SPARQL query string
        graph_data: Optional RDF graph data as string
        graph_file: Optional path to RDF file
        format: RDF serialization format (default: "turtle")

    Returns:
        Query results formatted as text

    Example:
        query = '''
        PREFIX ex: <http://example.org/>
        SELECT ?protein
        WHERE {
            ex:GeneX ex:encodes ?protein .
        }
        '''
        result = await query_graph_sparql(query, graph_file="bio.ttl")

    Setup:
        Install: pip install rdflib
    """
    try:
        if not RDFLIB_AVAILABLE:
            return "❌ Error: rdflib library not installed"

        if not graph_data and not graph_file:
            return "❌ Error: Must provide either graph_data or graph_file"

        # Create and load graph
        graph = Graph()

        if graph_data:
            graph.parse(data=graph_data, format=format)
        elif graph_file:
            graph.parse(graph_file, format=format)

        # Execute SPARQL query
        logger.info("Executing SPARQL query")
        results = graph.query(sparql_query)

        # Format results
        result_list = []
        for row in results:
            # Convert row to string representation
            row_values = [str(val) for val in row]
            result_list.append(row_values)

        if result_list:
            # Get variable names from query results
            var_names = [str(var) for var in results.vars] if results.vars else []

            output = (
                f"🔍 SPARQL Query Results\n"
                f"   Results found: {len(result_list)}\n"
            )

            if var_names:
                output += f"   Variables: {', '.join(var_names)}\n"

            output += "\n   **Results:**\n"

            for i, row in enumerate(result_list[:50], 1):  # Limit to 50 results
                output += f"   {i}. {' | '.join(row)}\n"

            if len(result_list) > 50:
                output += f"\n   ... and {len(result_list) - 50} more results\n"

            logger.info(f"SPARQL query returned {len(result_list)} results")
            return output
        else:
            return (
                f"ℹ️ No Results Found\n"
                f"   SPARQL query returned no matches"
            )

    except Exception as e:
        logger.error(f"Error executing SPARQL query: {e}")
        return f"❌ Error: {str(e)}"


async def create_simple_graph(
    triples: Annotated[List[tuple], "List of (subject, predicate, object) triples"],
    base_namespace: Annotated[str, "Base namespace URI (e.g., 'http://example.org/')"] = "http://example.org/"
) -> str:
    """
    Create a simple RDF knowledge graph from triples

    Args:
        triples: List of (subject, predicate, object) tuples
        base_namespace: Base URI namespace for the graph

    Returns:
        RDF graph serialized as Turtle format string

    Example:
        triples = [
            ("GeneX", "encodes", "ProteinY"),
            ("GeneX", "encodes", "ProteinZ"),
            ("ProteinY", "hasFunction", "Metabolism")
        ]
        result = await create_simple_graph(triples)
    """
    try:
        if not RDFLIB_AVAILABLE:
            return "❌ Error: rdflib library not installed"

        if not triples:
            return "❌ Error: No triples provided"

        # Create graph
        graph = Graph()
        ns = Namespace(base_namespace)

        # Add triples
        for subj, pred, obj in triples:
            subject_uri = ns[subj]
            predicate_uri = ns[pred]
            object_uri = ns[obj]

            graph.add((subject_uri, predicate_uri, object_uri))

        # Serialize to Turtle format
        turtle_data = graph.serialize(format="turtle")

        logger.info(f"Created graph with {len(triples)} triples")

        return (
            f"✅ Knowledge Graph Created\n"
            f"   Triples: {len(triples)}\n"
            f"   Namespace: {base_namespace}\n\n"
            f"   **RDF Data (Turtle format):**\n"
            f"   ```turtle\n{turtle_data}\n   ```"
        )

    except Exception as e:
        logger.error(f"Error creating graph: {e}")
        return f"❌ Error: {str(e)}"
