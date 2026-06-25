import json
import networkx as nx
import matplotlib.pyplot as plt

with open('C:/Users/User/.gemini/antigravity/scratch/aegis_project/data/simulated_iam_graph.json', 'r') as f:
    graph_data = json.load(f)

G = nx.DiGraph()

for node in graph_data['nodes']:
    G.add_node(node['id'], type=node['type'])
    
for edge in graph_data['edges']:
    G.add_edge(edge['source'], edge['target'], relation=edge['relation'])

source_node = 'internet'
target_node = 'AdminRole'
path = nx.shortest_path(G, source=source_node, target=target_node)

plt.figure(figsize=(10, 6))
pos = nx.spring_layout(G, seed=42)

nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=2000, font_size=9, font_weight='bold', arrows=True)
path_edges = list(zip(path, path[1:]))
nx.draw_networkx_nodes(G, pos, nodelist=path, node_color='red')
nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=2.0)
edge_labels = nx.get_edge_attributes(G, 'relation')
nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7)

plt.title('IAM Attack Path Simulation')
plt.savefig('C:/Users/User/.gemini/antigravity/brain/4cfe745b-8763-440d-89ab-55e5cc8ddd84/iam_graph.png')
