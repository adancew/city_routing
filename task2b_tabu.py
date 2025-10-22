# id, departure, arrival, start, end
import csv
import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, time, timedelta
import sys
import heapq
import time
import random
from task1bc_Astar import A_star_time
from task1d_Astar_modified import A_star_hybrid

from utils import *

def TimeDiffInMinutes(time_sooner, time_later):
    return time_later.hour * 60 + time_later.minute - time_sooner.hour * 60 - time_sooner.minute

def geo_distance(source_lat, source_len, dest_lat, dest_len):
    return ((source_lat - dest_lat) ** 2 + (source_len - dest_len) ** 2) ** 0.5

 # initial random solution
def initial_solution(stops_to_visit):
    stops_shuffled = stops_to_visit.copy()
    random.shuffle(stops_shuffled)
    return stops_shuffled

# make a neighboring solution by swapping two cities
def generate_neighbor(solution): # solution is an array of strings
    new_solution = solution.copy()
    stop1, stop2 = random.sample(range(len(solution)), 2)
    new_solution[stop1], new_solution[stop2] = new_solution[stop2], new_solution[stop1]
    return new_solution

# get distance between two cities - use A* from previous tasks
def distance_time_criterion(G, stop1, stop2, initial_time):
    travel_plan = A_star_time(G, stop1, stop2, initial_time) 
    if(travel_plan):
        return TimeDiffInMinutes(initial_time, travel_plan[-2][1]["arrival_time"]) 
    else:
        return int('inf')

# calculate total distance of a solution
def total_distance_time(G, start_with_solution, initial_time):
    total = 0
    for i in range(len(start_with_solution) - 1):
        total += distance_time_criterion(G, start_with_solution[i], start_with_solution[i+1], initial_time)
    total += distance_time_criterion(G, start_with_solution[-1], start_with_solution[0], initial_time)  # return to the start_stop
    return total

def tabu_time(G, start_stop, stops_to_visit, start_time):
    current_solution = initial_solution(stops_to_visit)
    best_solution = current_solution.copy()
    tabu_list = []
    MAX_ITERATIONS = len(stops_to_visit) ** 2
    MAX_TABU_LEN = 200

    for _ in range(MAX_ITERATIONS):
        neighbors = [generate_neighbor(current_solution) for _ in range(len(stops_to_visit))]
        neighbors.sort(key=lambda n : total_distance_time(G, [start_stop] + n, start_time)) # sort neighbors from the closest to us to the farthest
        
        for neighbor in neighbors: # find the closest neighbor NOT in tabu list
            if neighbor not in tabu_list:
                current_solution = neighbor
                break

        if (total_distance_time(G, [start_stop]+current_solution, initial_time) < 
                total_distance_time(G, [start_stop]+best_solution, initial_time)):
            best_solution = current_solution

        tabu_list.append(current_solution)
        if(len(tabu_list) > MAX_TABU_LEN): tabu_list.pop(0) # MODYFIKACJA DO ZADANIA 2B
        
    
    return best_solution


# get distance between two cities - use A* from previous tasks
def distance_lines_criterion(G, stop1, stop2, initial_time):
    travel_plan = A_star_hybrid(G, stop1, stop2, initial_time) 
    if(travel_plan):
        return TimeExtended.minute_diff(
                TimeExtended.str_to_time(initial_time), 
                TimeExtended.str_to_time(travel_plan[-2][1]["arrival_time"]))
    else:
        return int('inf')

# calculate total distance of a solution
def total_distance_lines(G, start_with_solution, initial_time):
    total = 0
    for i in range(len(start_with_solution) - 1):
        total += distance_lines_criterion(G, start_with_solution[i], start_with_solution[i+1], initial_time)
    total += distance_lines_criterion(G, start_with_solution[-1], start_with_solution[0], initial_time)  # return to the start_stop
    return total

def tabu_lines(G, start_stop, stops_to_visit, start_time):
    current_solution = initial_solution(stops_to_visit)
    best_solution = current_solution.copy()
    tabu_list = []
    MAX_ITERATIONS = len(stops_to_visit) ** 2
    MAX_TABU_LEN = 10*len(stops_to_visit) ** 2

    for _ in range(MAX_ITERATIONS):
        neighbors = [generate_neighbor(current_solution) for _ in range(len(stops_to_visit)**2)]
        neighbors.sort(key=lambda n : total_distance_lines(G, [start_stop] + n, start_time)) # sort neighbors from the closest to us to the farthest
        
        for neighbor in neighbors: # find the closest neighbor NOT in tabu list
            if neighbor not in tabu_list:
                current_solution = neighbor
                break

        if (total_distance_lines(G, [start_stop]+current_solution, initial_time) < 
                total_distance_lines(G, [start_stop]+best_solution, initial_time)):
            best_solution = current_solution

        tabu_list.append(current_solution)
        if(len(tabu_list) > MAX_TABU_LEN): tabu_list.pop(0) # MODYFIKACJA DO ZADANIA 2B
        
    
    return best_solution


if __name__ == "__main__":
    
    # example input: "Paprotna" "Bezpieczna; Syrokomli; Berenta" "p" "20:40:00"
    start_stop = sys.argv[1].strip()
    stops_to_visit = [stop.strip() for stop in sys.argv[2].split(';')]
    mode = sys.argv[3].strip()
    initial_time = sys.argv[4].strip()
    
    start_time = time.time()
    
    if(mode == 't'):

        G = load_graph_with_coordinates("connection_graph.csv")
        initial_time = datetime.strptime(initial_time, '%H:%M:%S')
        list_of_stops = tabu_time(G, start_stop, stops_to_visit, initial_time) + [start_stop]
        travel_plan = []
        src_stop = start_stop
        temp_start_time= initial_time
        total_cost = 0
        for i in range(1, len(list_of_stops)):
            if(i == len(list_of_stops) - 1):
                travel_plan+= A_star_time(G, src_stop, list_of_stops[i], temp_start_time)
            else:
                travel_plan+= A_star_time(G, src_stop, list_of_stops[i], temp_start_time)[:-1]
            src_stop = list_of_stops[i]
            cost = TimeDiffInMinutes(initial_time, travel_plan[-2][1]["arrival_time"])
            
            total_cost += cost
            temp_start_time = (temp_start_time + timedelta(minutes=cost))
        printSchedule(travel_plan) 
        end_time = time.time()
        print(f"cost (in minutes): {cost}, time: {end_time - start_time}")
        
    if(mode == 'p'):
        G = load_graph_string_time("connection_graph.csv")
        list_of_stops = tabu_lines(G, start_stop, stops_to_visit, initial_time) + [start_stop]
        travel_plan = []
        src_stop = start_stop
        temp_start_time = initial_time
        for i in range(1, len(list_of_stops)):
            if(i == len(list_of_stops) - 1):
                travel_plan+= A_star_hybrid(G, src_stop, list_of_stops[i], temp_start_time)
            else:
                travel_plan+= A_star_hybrid(G, src_stop, list_of_stops[i], temp_start_time)[:-1]
            src_stop = list_of_stops[i]
            cost = TimeExtended.minute_diff(
                TimeExtended.str_to_time(initial_time), 
                TimeExtended.str_to_time(travel_plan[-2][1]["arrival_time"]))
         
            temp_start_time = str(TimeExtended.add_minutes(TimeExtended.str_to_time(temp_start_time), cost))
            
        printScheduleTimeAsString(travel_plan) 
        end_time = time.time()
        print(f"cost (in minutes): {cost}, time: {end_time - start_time}")
    
    
    
