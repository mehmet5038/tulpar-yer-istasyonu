def plot_telemetry_graphs(self, data):
    x = list(range(len(data)))

    h1 = [float(row[6]) for row in data]
    h2 = [float(row[7]) for row in data]
    p1 = [float(row[4]) for row in data]
    p2 = [float(row[5]) for row in data]
    speed = [float(row[9]) for row in data]
    lat = [float(row[12]) for row in data]
    lon = [float(row[13]) for row in data]
    alt = [float(row[14]) for row in data]
    iot1 = [float(row[19]) for row in data]
    iot2 = [float(row[20]) for row in data]

    # --- YÜKSEKLİK ---
    self.height_plot.clear()
    self.height_legend.clear()
    c1 = self.height_plot.plot(x, h1, pen='r')
    c2 = self.height_plot.plot(x, h2, pen='b')
    self.height_legend.addItem(c1, "Yükseklik – Görev Yükü")
    self.height_legend.addItem(c2, "Yükseklik – Taşıyıcı")
    self.height_plot.setTitle("Yükseklik")
    self.height_plot.setLabel('left', "Yükseklik (m)")
    self.height_plot.setLabel('bottom', "")

    # --- BASINÇ ---
    self.pressure_plot.clear()
    self.pressure_legend.clear()
    c3 = self.pressure_plot.plot(x, p1, pen='g')
    c4 = self.pressure_plot.plot(x, p2, pen='y')
    self.pressure_legend.addItem(c3, "Basınç – Görev Yükü")
    self.pressure_legend.addItem(c4, "Basınç – Taşıyıcı")
    self.pressure_plot.setTitle("Basınç")
    self.pressure_plot.setLabel('left', "Basınç (Pa)")
    self.pressure_plot.setLabel('bottom', "")

    # --- İNİŞ HIZI ---
    self.speed_plot.clear()
    self.speed_legend.clear()
    c5 = self.speed_plot.plot(x, speed, pen='c')
    self.speed_legend.addItem(c5, "İniş Hızı")
    self.speed_plot.setTitle("İniş Hızı")
    self.speed_plot.setLabel('left', "İniş Hızı (m/s)")
    self.speed_plot.setLabel('bottom', "")

    # --- KONUM (LAT + LON) ---
    self.lat_long_plot.clear()
    self.lat_long_legend.clear()
    c6 = self.lat_long_plot.plot(x, lat, pen='r')
    c7 = self.lat_long_plot.plot(x, lon, pen='b')
    self.lat_long_legend.addItem(c6, "Latitude (enlem)")
    self.lat_long_legend.addItem(c7, "Longitude (boylam)")
    self.lat_long_plot.setTitle("Konum Bilgisi")
    self.lat_long_plot.setLabel('left', "Açı (°)")
    self.lat_long_plot.setLabel('bottom', "")

    # --- GPS ALTITUDE ---
    self.alt_plot.clear()
    self.alt_legend.clear()
    c8 = self.alt_plot.plot(x, alt, pen='w')
    self.alt_legend.addItem(c8, "GPS Yüksekliği")
    self.alt_plot.setTitle("GPS Yüksekliği")
    self.alt_plot.setLabel('left', "Yükseklik (m)")
    self.alt_plot.setLabel('bottom', "")

    # --- IoT SICAKLIK ---
    self.iot_temp_plot.clear()
    self.iot_temp_legend.clear()
    c9 = self.iot_temp_plot.plot(x, iot1, pen='orange')
    c10 = self.iot_temp_plot.plot(x, iot2, pen='purple')
    self.iot_temp_legend.addItem(c9, "IoT Sıcaklık 1")
    self.iot_temp_legend.addItem(c10, "IoT Sıcaklık 2")
    self.iot_temp_plot.setTitle("IoT Sıcaklık Verileri")
    self.iot_temp_plot.setLabel('left', "Sıcaklık (°C)")
    self.iot_temp_plot.setLabel('bottom', "")
