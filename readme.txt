The following repo contains severals algorithms that can calculate a route in public transportation.

Algorithms get necessary data from a csv file in the following format:
id_nr, company, line, departure_time, arrival_time, start_stop, end_stop, start_stop_latitide, start_stop_longitude, end_stop_latitude, end_stop_longitude
An example has been provided in file 'mini_graph.csv'.

In the case of Dijkstra algorithm, the input consists of the name of the starting stop, last stop and start time.
Example input: "Zajezdnia Obornicka" "Broniewskiego" "20:50:00"

In the case of A* you also need to provide "mode", that is information wheter the route should be optimised by time "t" or amount of transfers "p".
Example input: "Szczepin" "Psie Pole" "p" "10:00:00"

In the case of Tabu algorithm, the starting stop is also the end stop and you specify the list of stops to visit along the way. You also specify the mode (time "t" or amount of transfers "p") and start time.  
Example input: "Paprotna" "Bezpieczna; Syrokomli; Berenta" "p" "20:40:00"

The calculated route is always correct, but times can be sometimes slightly inaccurate.
