
import networkx as nx

# Create a directed graph
G = nx.DiGraph()

# Add RCAEval services
services = [
    "adservice",
    "cartservice",
    "checkoutservice",
    "currencyservice",
    "productcatalogservice"
]

G.add_nodes_from(services)

# Add dependency relationships
G.add_edges_from([
    ("adservice", "cartservice"),
    ("cartservice", "checkoutservice"),
    ("checkoutservice", "currencyservice"),
    ("checkoutservice", "productcatalogservice")
])

# Display the services and connections
print("Services:", list(G.nodes))
print("Dependencies:", list(G.edges))


# Find affected services
def get_affected_services(failed_service):

    affected = list(nx.descendants(G, failed_service))

    return affected


# Test the function
failed = "adservice"

affected = get_affected_services(failed)

print("\nFailed Service:", failed)
print("Affected Services:", affected)


# Find unaffected services
def get_unaffected_services(failed_service):

    affected = get_affected_services(failed_service)

    unaffected = [
        service for service in G.nodes
        if service != failed_service and service not in affected
    ]

    return unaffected


# Display unaffected services
unaffected = get_unaffected_services(failed)

print("Unaffected Services:", unaffected)


# Calculate failure impact
total = len(G.nodes)
affected_count = len(affected)

impact = (affected_count / total) * 100

print("\n--- FAILURE IMPACT REPORT ---")
print("Total Services:", total)
print("Affected Services:", affected_count)
print("Unaffected Services:", len(unaffected))
print("Impact Percentage:", round(impact, 2), "%")
