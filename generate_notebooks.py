import json

# 1. Anomaly Detection Notebook
anomaly_nb = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# AEGIS Module 2: CloudTrail Anomaly Detection\n",
    "This notebook uses Isolation Forest to detect anomalous IAM behavior from CloudTrail logs."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\n",
    "import numpy as np\n",
    "from sklearn.ensemble import IsolationForest\n",
    "import matplotlib.pyplot as plt\n",
    "\n",
    "# Simulated CloudTrail Features\n",
    "# Features: [HourOfDay, IsOutsideBusinessHours, IsSensitiveAPI, ErrorRate]\n",
    "data = {\n",
    "    'HourOfDay': [9, 10, 11, 14, 15, 16, 9, 10, 3, 2, 14, 15, 4],\n",
    "    'IsOutsideBusinessHours': [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1],\n",
    "    'IsSensitiveAPI': [0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 1],\n",
    "    'ErrorRate': [0.01, 0.05, 0.02, 0.01, 0.05, 0.02, 0.01, 0.02, 0.8, 0.9, 0.05, 0.01, 0.85]\n",
    "}\n",
    "df = pd.DataFrame(data)\n",
    "df"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Train Isolation Forest\n",
    "model = IsolationForest(contamination=0.2, random_state=42)\n",
    "df['AnomalyScore'] = model.fit_predict(df)\n",
    "\n",
    "# -1 indicates an anomaly, 1 indicates normal\n",
    "anomalies = df[df['AnomalyScore'] == -1]\n",
    "print(\"Anomalies Detected:\")\n",
    "display(anomalies)"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "plt.figure(figsize=(10,6))\n",
    "colors = {1: 'blue', -1: 'red'}\n",
    "plt.scatter(df['HourOfDay'], df['ErrorRate'], c=df['AnomalyScore'].map(colors), s=100)\n",
    "plt.title('CloudTrail Anomaly Detection: Hour of Day vs Error Rate')\n",
    "plt.xlabel('Hour of Day')\n",
    "plt.ylabel('Error Rate')\n",
    "plt.grid(True)\n",
    "plt.show()"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "name": "python",
   "version": "3.9"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}

with open('notebooks/01_anomaly_detection.ipynb', 'w') as f:
    json.dump(anomaly_nb, f, indent=1)


# 2. Attack Path Simulation Notebook
attack_nb = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# AEGIS Module 2: Attack Path Prediction (Graph Analysis)\n",
    "Simulating Amazon Neptune using NetworkX to find shortest paths for privilege escalation."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import json\n",
    "import networkx as nx\n",
    "import matplotlib.pyplot as plt\n",
    "\n",
    "# Load simulated IAM graph data\n",
    "with open('../data/simulated_iam_graph.json', 'r') as f:\n",
    "    graph_data = json.load(f)\n",
    "\n",
    "G = nx.DiGraph()\n",
    "\n",
    "for node in graph_data['nodes']:\n",
    "    G.add_node(node['id'], type=node['type'])\n",
    "    \n",
    "for edge in graph_data['edges']:\n",
    "    G.add_edge(edge['source'], edge['target'], relation=edge['relation'])\n",
    "\n",
    "print(f\"Graph loaded with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges.\")"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Find Shortest Path from Internet to AdminRole\n",
    "source_node = 'internet'\n",
    "target_node = 'AdminRole'\n",
    "\n",
    "try:\n",
    "    path = nx.shortest_path(G, source=source_node, target=target_node)\n",
    "    print(\"ATTACK PATH DETECTED!\")\n",
    "    print(\" -> \".join(path))\n",
    "except nx.NetworkXNoPath:\n",
    "    print(\"No attack path found. Environment is secure.\")"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Visualize the Graph\n",
    "plt.figure(figsize=(12, 8))\n",
    "pos = nx.spring_layout(G, seed=42)\n",
    "\n",
    "# Draw normal nodes\n",
    "nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=2500, font_size=10, font_weight='bold', arrows=True)\n",
    "\n",
    "# Highlight the attack path\n",
    "path_edges = list(zip(path, path[1:]))\n",
    "nx.draw_networkx_nodes(G, pos, nodelist=path, node_color='red')\n",
    "nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=2.0)\n",
    "\n",
    "edge_labels = nx.get_edge_attributes(G, 'relation')\n",
    "nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8)\n",
    "\n",
    "plt.title('IAM Attack Path Simulation')\n",
    "plt.show()"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "name": "python",
   "version": "3.9"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}

with open('notebooks/02_attack_path_simulation.ipynb', 'w') as f:
    json.dump(attack_nb, f, indent=1)

print("Notebooks created successfully!")
