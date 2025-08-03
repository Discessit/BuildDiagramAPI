from diagrams import Diagram, Cluster
from diagrams.aws.compute import EC2
from diagrams.aws.database import RDS
from diagrams.aws.network import ALB
from diagrams.aws.integration import SQS
from diagrams.aws.management import Cloudwatch
import os
import re
from src.utils.logger import logger
import uuid

class DiagramTool:
    def __init__(self, temp_dir: str):
        self.temp_dir = temp_dir
        os.makedirs(temp_dir, exist_ok=True)


    def create_diagram(self, name: str, nodes: list, connections: list) -> str:
        try:
            safe_name = re.sub(r"[^\w\s-]", "_", name.strip()).replace(" ", "_") + f"_{uuid.uuid4().hex[:8]}"
            output_path = os.path.join(self.temp_dir, f"{safe_name}.png")

            logger.debug(f"Creating diagram at: {output_path}")
            with Diagram(
                name,
                show=False,
                direction="TB",
                outformat="png",
                filename=os.path.join(self.temp_dir, safe_name),
                graph_attr={"splines": "ortho", "rankdir": "TB", "nodesep": "1", "ranksep": "1"},
                node_attr={"fontsize": "12", "shape": "box"},
            ):
                node_map = {}
                cluster_subnodes = {}

                # Entry Point (Load Balancer)
                with Cluster("Entry Point", graph_attr={"bgcolor": "#E6F3FA"}):
                    for node in nodes:
                        if node["type"] == "load_balancer":
                            node_map[node["id"]] = ALB(node["label"])

                # Services Layer (Clusters of EC2)
                with Cluster("Services Layer", graph_attr={"bgcolor": "#F0F8FF"}):
                    for node in nodes:
                        if node["type"] == "cluster":
                            with Cluster(node["label"], graph_attr={"rank": "same"}):
                                cluster_subnodes[node["id"]] = []
                                for subnode in sorted(node.get("nodes", []), key=lambda x: x["label"]):
                                    if subnode["type"] == "compute":
                                        ec2_node = EC2(subnode["label"])
                                        node_map[subnode["id"]] = ec2_node
                                        cluster_subnodes[node["id"]].append(subnode["id"])

                # Shared Resources
                with Cluster("Shared Resources", graph_attr={"bgcolor": "#E8ECEF"}):
                    for node in nodes:
                        if node["type"] == "database":
                            node_map[node["id"]] = RDS(node["label"])
                        elif node["type"] == "queue":
                            node_map[node["id"]] = SQS(node["label"])
                        elif node["type"] == "monitoring":
                            node_map[node["id"]] = Cloudwatch(node["label"])

                # Connections with cluster support
                for conn in connections:
                    source_id = conn["source"]
                    target_id = conn["target"]

                    source_nodes = []
                    target_nodes = []

                    if source_id in node_map:
                        source_nodes.append(node_map[source_id])
                    elif source_id in cluster_subnodes:
                        for sub_id in cluster_subnodes[source_id]:
                            if sub_id in node_map:
                                source_nodes.append(node_map[sub_id])

                    if target_id in node_map:
                        target_nodes.append(node_map[target_id])
                    elif target_id in cluster_subnodes:
                        for sub_id in cluster_subnodes[target_id]:
                            if sub_id in node_map:
                                target_nodes.append(node_map[sub_id])

                    if not source_nodes or not target_nodes:
                        logger.warning(f"Skipping invalid connection: {conn}")
                        continue

                    for src in source_nodes:
                        for tgt in target_nodes:
                            src >> tgt

            if not os.path.exists(output_path):
                raise ValueError("Diagram file was not created")

            logger.info(f"Diagram created at: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Diagram creation failed: {str(e)}")
            raise ValueError(f"Diagram creation failed: {str(e)}")
        