def plot_telemetry_graphs(self, data):
    x = list(range(len(data)))

    h     = [float(row[5])  for row in data]
    p     = [float(row[4])  for row in data]
    speed = [float(row[6])  for row in data]
    lat   = [float(row[9])  for row in data]
    lon   = [float(row[10]) for row in data]
    alt   = [float(row[11]) for row in data]
    pitch = [float(row[12]) for row in data]
    roll  = [float(row[13]) for row in data]
    yaw   = [float(row[14]) for row in data]

    # --- YÜKSEKLİK ---
    self.height_plot.clear()
    self.height_legend.clear()
    c1 = self.height_plot.plot(x, h, pen='r')
    self.height_legend.addItem(c1, "Yükseklik")
    self.height_plot.setTitle("Yükseklik")
    self.height_plot.setLabel('left', "Yükseklik (m)")
    self.height_plot.setLabel('bottom', "")

    # --- BASINÇ ---
    self.pressure_plot.clear()
    self.pressure_legend.clear()
    c2 = self.pressure_plot.plot(x, p, pen='g')
    self.pressure_legend.addItem(c2, "Basınç")
    self.pressure_plot.setTitle("Basınç")
    self.pressure_plot.setLabel('left', "Basınç (Pa)")
    self.pressure_plot.setLabel('bottom', "")

    # --- İNİŞ HIZI ---
    self.speed_plot.clear()
    self.speed_legend.clear()
    c3 = self.speed_plot.plot(x, speed, pen='c')
    self.speed_legend.addItem(c3, "İniş Hızı")
    self.speed_plot.setTitle("İniş Hızı")
    self.speed_plot.setLabel('left', "İniş Hızı (m/s)")
    self.speed_plot.setLabel('bottom', "")

    # --- KONUM (LAT + LON) ---
    self.lat_long_plot.clear()
    self.lat_long_legend.clear()
    c4 = self.lat_long_plot.plot(x, lat, pen='r')
    c5 = self.lat_long_plot.plot(x, lon, pen='b')
    self.lat_long_legend.addItem(c4, "Latitude (enlem)")
    self.lat_long_legend.addItem(c5, "Longitude (boylam)")
    self.lat_long_plot.setTitle("Konum Bilgisi")
    self.lat_long_plot.setLabel('left', "Açı (°)")
    self.lat_long_plot.setLabel('bottom', "")

    # --- GPS YÜKSEKLİĞİ ---
    self.alt_plot.clear()
    self.alt_legend.clear()
    c6 = self.alt_plot.plot(x, alt, pen='w')
    self.alt_legend.addItem(c6, "GPS Yüksekliği")
    self.alt_plot.setTitle("GPS Yüksekliği")
    self.alt_plot.setLabel('left', "Yükseklik (m)")
    self.alt_plot.setLabel('bottom', "")

    # --- PITCH / ROLL / YAW (IoT slotu → yönelim geçmişi) ---
    self.iot_temp_plot.clear()
    self.attitude_legend.clear()
    c7 = self.iot_temp_plot.plot(x, pitch, pen='r')
    c8 = self.iot_temp_plot.plot(x, roll,  pen='g')
    c9 = self.iot_temp_plot.plot(x, yaw,   pen='b')
    self.attitude_legend.addItem(c7, "Pitch")
    self.attitude_legend.addItem(c8, "Roll")
    self.attitude_legend.addItem(c9, "Yaw")
    self.iot_temp_plot.setTitle("Pitch / Roll / Yaw")
    self.iot_temp_plot.setLabel('left', "Açı (°)")
    self.iot_temp_plot.setLabel('bottom', "")
