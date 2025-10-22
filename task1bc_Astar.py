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

# A* with minimising either time or number of transfers 

def TimeDiffInMinutes(time_sooner, time_later):
    return time_later.hour * 60 + time_later.minute - time_sooner.hour * 60 - time_sooner.minute

def geo_distance(source_lat, source_len, dest_lat, dest_len):
    return ((source_lat - dest_lat) ** 2 + (source_len - dest_len) ** 2) ** 0.5

def A_star_time(G, start_stop, end_stop, start_time):
    # Initialize distances dictionary to store the estimated shortest distance from the source node
    # Initialize a priority queue to store nodes to be visited
    distances = {node: float('inf') for node in G.nodes()}
    distances[start_stop] = 0 
    previous_nodes = {node: None for node in G.nodes()}  # for recreating the path
    priority_queue = [(0, start_stop)]
    visited = []
    
    dest_any_vertex = list(G[end_stop].values())[0][0]
    end_stop_lat = dest_any_vertex['end_stop_lat']
    end_stop_lon = dest_any_vertex['end_stop_lon']
    
    # Loop until the priority queue is empty
    while priority_queue:
       
        # Pop the node with the smallest estimated distance from the priority queue
        current_distance, current_node = heapq.heappop(priority_queue)
        visited.append(current_node)

        # If we've reached the target node, return the path - this is a difference from Dijkstra
        if current_node == end_stop:
            path = [end_stop]
            prev_name_and_vertice = previous_nodes[end_stop]
            while(prev_name_and_vertice):
                #print(prev_name_and_vertice[0])
                path.append(prev_name_and_vertice)
                prev_name_and_vertice = previous_nodes[prev_name_and_vertice[0]]
            path.reverse()
            
            return (path)
        
        # iterate through neighbors of the current node
        for neighbor in G.neighbors(current_node):

            if(neighbor in visited): continue

            # time of the arrival at the currently considered stop
            if(previous_nodes[neighbor]):
                current_time = previous_nodes[neighbor][1]['arrival_time']
            else:
                current_time = (start_time + timedelta(minutes=current_distance)).time()

            # list of vertices leading to currently considered neighbor,
            # where the departure is after or exactly at the moment of arrival to current node.
            vertices_to_neighbor = list(filter(lambda v: v['departure_time'] >= current_time, G[current_node][neighbor].values()))
            if (not vertices_to_neighbor): continue # if there are any buses from here onward
            
            # calculate the distance from the source to the neighbor via the current node.
            # Here, the cost of moving from a to b is measured as time between arriving to a and arriving to b
            #print(neighbor + ' ' + str(len(vertices_to_neighbor)))
            bestArrivalTime = min([v["arrival_time"] for v in vertices_to_neighbor])
            # if there are multiple stops with the same arrival time, pick whatever
            bestVertice = list(filter(lambda v: v['arrival_time'] == bestArrivalTime, vertices_to_neighbor))[0]
            bestDistance = current_distance + TimeDiffInMinutes(current_time, bestArrivalTime)

            # the calculated distance is smaller than the previously recorded distance to the neighbor, update it
            if bestDistance < distances[neighbor]:
                distances[neighbor] = bestDistance + geo_distance(bestVertice['end_stop_lat'], bestVertice['end_stop_lon'], end_stop_lat, end_stop_lon) # here is another difference from Dijkstra
                previous_nodes[neighbor] = (current_node, bestVertice)
                heapq.heappush(priority_queue, (bestDistance, neighbor))
            
    # if no path was found
    return ([])


def A_star_lines(G, start_stop, end_stop, start_time):
    # Initialize distances dictionary to store the estimated shortest distance from the source node
    # Initialize a priority queue to store nodes to be visited
    distances = {node: float('inf') for node in G.nodes()}
    distances[start_stop] = 0
    previous_nodes = {node: None for node in G.nodes()}  # for recreating the path
    priority_queue = [(0, 0, "NO LINE", start_stop)] # distance - number of line changes; time elapsed in minutes; line name; vertice name
    visited = []
    
    dest_any_vertex = list(G[end_stop].values())[0][0]
    end_stop_lat = dest_any_vertex['end_stop_lat']
    end_stop_lon = dest_any_vertex['end_stop_lon']
    
    # Loop until the priority queue is empty
    while priority_queue:
       
        # Pop the node with the smallest estimated distance from the priority queue
        current_distance, time_elapsed, current_line, current_node = heapq.heappop(priority_queue)
        visited.append(current_node)

        # If we've reached the target node, return the path - this is a difference from Dijkstra
        if current_node == end_stop:
            path = [end_stop]
            prev_name_and_vertice = previous_nodes[end_stop]
            while(prev_name_and_vertice):
                #print(prev_name_and_vertice[0])
                path.append(prev_name_and_vertice)
                prev_name_and_vertice = previous_nodes[prev_name_and_vertice[0]]
            path.reverse()
            
            return (path)
        
        # iterate through neighbors of the current node
        for neighbor in G.neighbors(current_node):
            
            if(neighbor in visited): continue

            # time of the arrival at the currently considered stop
            if(previous_nodes[neighbor]):
                current_time_obj =  TimeExtended.str_to_time(previous_nodes[neighbor][1]['arrival_time'])
            else:
                start_time_obj = TimeExtended.str_to_time(start_time)
                current_time_obj = start_time_obj.add_minutes(time_elapsed) 

            # list of vertices leading to currently considered neighbor,
            # where the departure is after or exactly at the moment of arrival to current node.
            vertices_to_neighbor = list(filter(lambda v:  TimeExtended.minute_diff(current_time_obj, TimeExtended.str_to_time(v['departure_time'])) >= 0, 
                                               G[current_node][neighbor].values()))
            
            if (not vertices_to_neighbor): continue # if there are no buses from here onward

            # calculate the distance from the source to the neighbor via the current node.
            # Here, the cost of moving from a to b is measured as amount of stops between stops a and b
            
            # get vertices that do not require line change. 
            candidates = list(filter(lambda v: str(v["line"]) == str(current_line), vertices_to_neighbor))
            added_distance = 0
            # if no such vertice was found, then all neighbors are candidates:
            if(not candidates): 
                candidates = vertices_to_neighbor
                added_distance = 1
            # pick the first candidate
            bestDistance = added_distance + current_distance
            bestVertice = candidates[0]
            newLine = bestVertice["line"]

            # the calculated distance is smaller than the previously recorded distance to the neighbor, update it
            if bestDistance < distances[neighbor]:
                distances[neighbor] = (bestDistance +
                    geo_distance(bestVertice['end_stop_lat'], bestVertice['end_stop_lon'], end_stop_lat, end_stop_lon)) # here is another difference from Dijkstra
                previous_nodes[neighbor] = (current_node, bestVertice)

                heapq.heappush(priority_queue, 
                               (bestDistance,
                               TimeExtended.minute_diff(start_time_obj, TimeExtended.str_to_time(bestVertice['arrival_time'])), 
                               str(newLine),
                               str(neighbor)))
            
    # if no path was found
    return ([])



if __name__ == "__main__":
    
    # example input: "Szczepin" "Psie Pole" "p" "10:00:00"
    start_stop = sys.argv[1].strip('"')
    end_stop = sys.argv[2].strip('"')
    mode = sys.argv[3].strip('"')
    
    start_time = time.time()
    
    if(mode == 't'):
        # this version only works for "correct" hours, that is, between 0 and 23.
        G = load_graph_with_coordinates("connection_graph.csv")
        initial_time = datetime.strptime(sys.argv[4].strip('"'), '%H:%M:%S')
        travel_plan = A_star_time(G, start_stop, end_stop, initial_time) 
        printSchedule(travel_plan)
        cost = TimeDiffInMinutes(initial_time, travel_plan[-2][1]["arrival_time"]) 
    if(mode == 'p'):
        G = load_graph_string_time("connection_graph.csv")
        initial_time = sys.argv[4].strip('"')
        travel_plan = A_star_lines(G, start_stop, end_stop, sys.argv[4].strip('"'))  
        printScheduleTimeAsString(travel_plan)
        cost = TimeExtended.minute_diff(
            TimeExtended.str_to_time(initial_time), 
            TimeExtended.str_to_time(travel_plan[-2][1]["arrival_time"]))
    
    end_time = time.time()
    

    print(f"cost (in minutes): {cost}, time: {end_time - start_time}")
