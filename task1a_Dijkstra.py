# id, departure, arrival, start, end
import csv
import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, time, timedelta
import sys
import heapq
import time

from utils import *

# Dijkstra with time criterion
def Dijkstra_time(G, start_stop, end_stop, start_time):
    
    distances = {node: float('inf') for node in G.nodes()}
    distances[start_stop] = 0
    previous_nodes = {node: None for node in G.nodes()}  # for recreating the path
    priority_queue = [(0, start_stop)] # edges left to visit
    visited = []

    while priority_queue:
        # pick an edge with lowest cost from the queue
        current_distance, current_node = heapq.heappop(priority_queue)
        visited.append(current_node)
    
        # iterate through neighbors of the current node
        for neighbor in G.neighbors(current_node):

            if(neighbor in visited): continue

            # time of the arrival at the currently considered stop
            start_time_obj = TimeExtended.str_to_time(start_time)
            
            current_time_obj = (start_time_obj.add_minutes(current_distance))
            
            current_time_str = str(current_time_obj)
            # list of vertives leading to currently considered neighbor,
            # where the departure is after or exactly at the moment of arrival to current node.
            vertices_to_neighbor = list(filter(lambda v: v['departure_time'] >= current_time_str, 
                                               G[current_node][neighbor].values()))
           
            if not vertices_to_neighbor: continue # check if there is anywhere left to go
            
            # calculate the distance from the source to the neighbor via the current node.
            # Here, the cost of moving from a to b is measured as time between arriving to a and arriving to b
            bestArrivalTime = min([v["arrival_time"] for v in vertices_to_neighbor])
            bestVertice = list(filter(lambda v: v['arrival_time'] == bestArrivalTime, vertices_to_neighbor))[0]
            bestDistance = TimeExtended.minute_diff(current_time_obj, TimeExtended.str_to_time(bestArrivalTime))
           
            # if this distance is smaller than the previously recorded distance to the neighbor, update it
            if bestDistance < distances[neighbor]:
                distances[neighbor] = current_distance + bestDistance
                previous_nodes[neighbor] = (current_node, bestVertice)
                heapq.heappush(priority_queue, (bestDistance, neighbor))
    
    path = [end_stop]
    prev_name_and_vertice = previous_nodes[end_stop]
    while(prev_name_and_vertice):
        path.append(prev_name_and_vertice)
        prev_name_and_vertice = previous_nodes[prev_name_and_vertice[0]]
    path.reverse()
    return (path, distances[end_stop])


if __name__ == "__main__":
    
    # example: "Zajezdnia Obornicka" "Broniewskiego" "20:50:00"
    start_stop = sys.argv[1].strip('"')
    end_stop = sys.argv[2].strip('"')
    initial_time = sys.argv[3].strip('"')

    G = load_graph_string_time("micro_graph.csv")
    start_time = time.time()
    (travel_plan, cost) = Dijkstra_time(G, start_stop, end_stop, initial_time)  

    end_time = time.time()
    
    printScheduleTimeAsString(travel_plan)

    print(f"cost (in minutes): {cost}, time: {end_time - start_time}")