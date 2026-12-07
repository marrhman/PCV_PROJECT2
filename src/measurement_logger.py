import csv
import os
from datetime import datetime


class MeasurementLogger:

    def __init__(self, output_path):

        self.output_path = output_path

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Create CSV with header if it does not exist
        if not os.path.exists(output_path):

            with open(output_path, "w", newline="") as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Timestamp",
                    "Measurement",
                    "Distance_cm",
                    "Point1_X",
                    "Point1_Y",
                    "Point2_X",
                    "Point2_Y"
                ])

    def save(self, measurement, distance, point1, point2):

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with open(self.output_path, "a", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                timestamp,
                measurement,
                round(distance, 2),
                point1[0],
                point1[1],
                point2[0],
                point2[1]
            ])

        print(
            f"[SAVED] {measurement}: {distance:.2f} cm"
        )