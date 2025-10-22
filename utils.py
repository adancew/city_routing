import networkx as nx
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from IPython.display import Image

# Helper class to manage hours such as "28:30:00"
class TimeExtended:
    def __init__(self, h, m, s):
        self.hours = h
        self.minutes = m
        self.seconds = s

    def minute_diff(time1, time2): # if time1 < time2 then minutediff > 0
        return (time2.hours - time1.hours) * 60 + (time2.minutes - time1.minutes)

    def str_to_time(time_str):
        arr = time_str.strip().split(":")
        return TimeExtended(int(arr[0]), int(arr[1]), int(arr[2]))
    
    def add_minutes(self, m):
        new_total_minutes = self.hours*60 + self.minutes + m
        return TimeExtended(
                    new_total_minutes//60,
                    new_total_minutes % 60,
                    self.seconds)
        
    def __str__(self):
        return (f"{self.hours}:{self.minutes}:{self.seconds}")

# Time is represented as a string. Vertices include coortinates. 
def load_graph_string_time(filename):
    df = pd.read_csv(filename)
   
    G = nx.from_pandas_edgelist(df, 'start_stop', 'end_stop', 
                                    ['line', 'departure_time', 'arrival_time',
                                     'start_stop_lat','start_stop_lon','end_stop_lat','end_stop_lon'],
                                    create_using=nx.MultiDiGraph())
    return G

# Excludes entries with incorrect time. No coordinates.
def load_graph(filename):
    df = pd.read_csv(filename)
   
    df.loc[:, 'departure_time'] = df['departure_time'].apply(lambda str_time: datetime.strptime(str_time, '%H:%M:%S').time())
    df.loc[:, 'arrival_time'] = df['arrival_time'].apply(lambda str_time: datetime.strptime(str_time, '%H:%M:%S').time())

    G = nx.from_pandas_edgelist(df, 'start_stop', 'end_stop', 
                                    ['line', 'departure_time', 'arrival_time'],
                                    create_using=nx.MultiDiGraph())
    return G

# Excludes entries with incorrect time. Includes coordinates.
def load_graph_with_coordinates(filename):
    df = pd.read_csv(filename)

    df = df[df['departure_time'].str[:2] < "24"]
    df = df[df['arrival_time'].str[:2] < "24"]
   
    df.loc[:, 'departure_time'] = df['departure_time'].apply(lambda str_time: datetime.strptime(str_time, '%H:%M:%S').time())
    df.loc[:, 'arrival_time'] = df['arrival_time'].apply(lambda str_time: datetime.strptime(str_time, '%H:%M:%S').time())

    G = nx.from_pandas_edgelist(df, 'start_stop', 'end_stop', 
                                    ['line', 'departure_time', 'arrival_time', 
                                     'start_stop_lat','start_stop_lon','end_stop_lat','end_stop_lon'],
                                    create_using=nx.MultiDiGraph())
    return G

# Visualize graph. Multiple edges between A and B are drawn as one edge. 
def draw_graph(G):
    pos_dict = nx.spring_layout(G) # assign positions to edges so they cluster nicely - 
    nx.draw_networkx(G, pos_dict, with_labels=True, linewidths=1, font_size=12, 
                        node_color='lime', node_size=1000, edge_color='black')
    plt.show()
    
# difference in minutes between datetime objects
def TimeDiffInMinutes(time_sooner, time_later):
    return time_later.hour * 60 + time_later.minute - time_sooner.hour * 60 - time_sooner.minute

# takes a list of stops and shows only those where there is a change of line
# example schedule entry:
#('Bezpieczna', {'line': 'A', 'departure_time': datetime.time(20, 55), 'arrival_time': datetime.time(20, 57)})
# last entry in schedule is just a stop name: "Broniewskiego"
def printSchedule(schedule):
    prevLine = ""
    
    for i in range(len(schedule)-1):
        stop = schedule[i][0]
        line = schedule[i][1]['line']
        
        if(line != prevLine):
            
            dept_time = schedule[i][1]["departure_time"].strftime("%H:%M:%S")
            if(i-1>=0): 
                arr_time = schedule[i-1][1]["arrival_time"].strftime("%H:%M:%S")
                print("%s %s" % (stop, arr_time))
            print("[%s] %s %s -> " % (line, stop, dept_time), end="")
            prevLine = line
    if(len(schedule) > 1):
        print("%s %s" % (schedule[-1], schedule[-2][1]["arrival_time"]))
    else:
        print(schedule)

# prints a schedule where dates are stored as strings
def printScheduleTimeAsString(schedule):
    prevLine = ""
    for i in range(len(schedule)-1):
        stop = schedule[i][0]
        line = schedule[i][1]['line']
        
        if(line != prevLine):
            
            dept_time = schedule[i][1]["departure_time"]
            if(i-1>=0): 
                arr_time = schedule[i-1][1]["arrival_time"]
                print("%s %s" % (stop, arr_time))
            print("[%s] %s %s -> " % (line, stop, dept_time), end="")
            prevLine = line
    if(len(schedule) > 1):
        print("%s %s" % (schedule[-1], schedule[-2][1]["arrival_time"]))
    else:
        print(schedule)
