[out:json][timeout:120];
(
  way["amenity"~"^(hospital|clinic|university|college|school|bus_station)$"]["name"](3.4878,98.5926,3.7967,98.7456);
  relation["amenity"~"^(hospital|clinic|university|college|school|bus_station)$"]["name"]["type"="multipolygon"](3.4878,98.5926,3.7967,98.7456);
  way["railway"="station"]["name"](3.4878,98.5926,3.7967,98.7456);
  way["leisure"="park"]["name"](3.4878,98.5926,3.7967,98.7456);
  relation["leisure"="park"]["name"]["type"="multipolygon"](3.4878,98.5926,3.7967,98.7456);
  way["place"="square"]["name"](3.4878,98.5926,3.7967,98.7456);
  way["tourism"~"^(attraction|museum|zoo)$"]["name"](3.4878,98.5926,3.7967,98.7456);
  relation["tourism"~"^(attraction|museum|zoo)$"]["name"]["type"="multipolygon"](3.4878,98.5926,3.7967,98.7456);
);out geom;
