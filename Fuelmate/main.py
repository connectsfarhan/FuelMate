
import os

from kivy.app import App
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout

from services.fuel_calculator import FuelCalculator
from services.database import FuelDatabase


KV = """
ScreenManager:

    Screen:
        name: "home"

        BoxLayout:
            orientation: "vertical"
            padding: "20dp"
            spacing: "12dp"

            canvas.before:
                Color:
                    rgba: 0.055, 0.07, 0.10, 1
                Rectangle:
                    pos: self.pos
                    size: self.size

            Label:
                text: "FuelMate"
                font_size: "28sp"
                bold: True
                color: 0.3, 0.9, 0.6, 1
                size_hint_y: None
                height: "45dp"

            Label:
                text: "YOUR NEXT REFUEL TARGET"
                font_size: "12sp"
                color: 0.6, 0.7, 0.8, 1
                size_hint_y: None
                height: "22dp"

            Label:
                id: next_refuel
                text: "Not calculated"
                font_size: "32sp"
                bold: True
                color: 0.3, 0.9, 0.6, 1
                size_hint_y: None
                height: "55dp"

            Label:
                id: remaining
                text: "Calculate your next refuel"
                color: 0.7, 0.75, 0.8, 1
                size_hint_y: None
                height: "25dp"

            Label:
                text: "CURRENT ODOMETER (KM)"
                color: 0.7, 0.8, 0.9, 1
                size_hint_y: None
                height: "22dp"

            TextInput:
                id: current_km
                input_filter: "float"
                multiline: False
                font_size: "20sp"
                size_hint_y: None
                height: "45dp"

            Label:
                text: "PETROL PRICE / LITRE (₹)"
                color: 0.7, 0.8, 0.9, 1
                size_hint_y: None
                height: "22dp"

            TextInput:
                id: petrol_price
                input_filter: "float"
                multiline: False
                size_hint_y: None
                height: "45dp"

            Label:
                text: "BIKE MILEAGE (KM/L)"
                color: 0.7, 0.8, 0.9, 1
                size_hint_y: None
                height: "22dp"

            TextInput:
                id: mileage
                input_filter: "float"
                multiline: False
                size_hint_y: None
                height: "45dp"

            Button:
                text: "SAVE SETTINGS"
                size_hint_y: None
                height: "42dp"
                background_normal: ""
                background_color: 0.15, 0.25, 0.32, 1
                on_release: app.save_settings()

            Spinner:
                id: mode
                text: "Litres"
                values: ["Litres", "Price (₹)", "Kilometres"]
                size_hint_y: None
                height: "48dp"

            TextInput:
                id: fuel_value
                hint_text: "Enter amount"
                input_filter: "float"
                multiline: False
                size_hint_y: None
                height: "48dp"

            Button:
                text: "CALCULATE NEXT REFUEL"
                size_hint_y: None
                height: "52dp"
                background_normal: ""
                background_color: 0.1, 0.65, 0.4, 1
                on_release: app.calculate_fuel()

            Label:
                id: result
                text: ""
                color: 1, 1, 1, 1
                font_size: "15sp"

            Widget:
                size_hint_y: 1

            BoxLayout:
                size_hint_y: None
                height: "50dp"
                spacing: "10dp"

                Button:
                    text: "HOME"
                    background_normal: ""
                    background_color: 0.1, 0.65, 0.4, 1

                Button:
                    text: "HISTORY"
                    background_normal: ""
                    background_color: 0.15, 0.25, 0.32, 1
                    on_release: app.open_history()


    Screen:
        name: "history"

        BoxLayout:
            orientation: "vertical"
            padding: "15dp"
            spacing: "10dp"

            canvas.before:
                Color:
                    rgba: 0.055, 0.07, 0.10, 1
                Rectangle:
                    pos: self.pos
                    size: self.size

            Label:
                text: "Fuel History"
                font_size: "26sp"
                bold: True
                color: 0.3, 0.9, 0.6, 1
                size_hint_y: None
                height: "50dp"

            ScrollView:

                BoxLayout:
                    id: history_list
                    orientation: "vertical"
                    spacing: "12dp"
                    padding: "5dp"
                    size_hint_y: None
                    height: self.minimum_height

            BoxLayout:
                size_hint_y: None
                height: "50dp"

                Button:
                    text: "BACK TO HOME"
                    background_normal: ""
                    background_color: 0.1, 0.65, 0.4, 1
                    on_release: app.go_home()
"""


class FuelMateApp(App):

    def build(self):

        self.title = "FuelMate"

        db_path = os.path.join(
            self.user_data_dir,
            "fuelmate.db"
        )

        self.db = FuelDatabase(db_path)

        self.root = Builder.load_string(KV)

        self.load_settings()

        return self.root

    def load_settings(self):

        settings = self.db.get_settings()

        home = self.root.get_screen("home")

        self.root.ids.current_km.text = str(
            settings["current_km"]
        )

        self.root.ids.petrol_price.text = str(
            settings["petrol_price"]
        )

        self.root.ids.mileage.text = str(
            settings["mileage"]
        )

        target = settings["next_refuel_km"]

        if target > 0:

            self.root.ids.next_refuel.text = (
                f"{target:,.0f} KM"
            )

            current = settings["current_km"]

            remaining = target - current

            self.root.ids.remaining.text = (
                f"{remaining:,.0f} KM remaining"
            )

    def save_settings(self):

        try:

            home = self.root.get_screen("home")

            current_km = float(
                self.root.ids.current_km.text
            )

            petrol_price = float(
                self.root.ids.petrol_price.text
            )

            mileage = float(
                self.root.ids.mileage.text
            )

            if current_km < 0 or petrol_price <= 0 or mileage <= 0:
                raise ValueError("Enter valid positive values")

            self.db.update_setting(
                "current_km", current_km
            )

            self.db.update_setting(
                "petrol_price", petrol_price
            )

            self.db.update_setting(
                "mileage", mileage
            )

            # Do not change next_refuel_km here.
            # The previous target must be preserved.

            target = self.db.get_settings()["next_refuel_km"]

            if target > 0:
                self.root.ids.remaining.text = (
                    f"{target - current_km:,.0f} KM remaining"
                )

            self.show_message("Settings saved successfully!")

        except ValueError as error:

            self.show_message(str(error))

    def calculate_fuel(self):

        try:

            home = self.root.get_screen("home")

            current_km = float(
                self.root.ids.current_km.text
            )

            petrol_price = float(
                self.root.ids.petrol_price.text
            )

            mileage = float(
                self.root.ids.mileage.text
            )

            value = float(
                self.root.ids.fuel_value.text
            )

            if current_km < 0 or petrol_price <= 0 or mileage <= 0:
                raise ValueError("Enter valid settings")

            mode = self.root.ids.mode.text

            mode_mapping = {
                "Litres": "litres",
                "Price (₹)": "price",
                "Kilometres": "km"
            }

            calculator = FuelCalculator(
                petrol_price,
                mileage
            )

            result = calculator.calculate(
                current_km,
                mode_mapping[mode],
                value
            )

            # Save current settings

            self.db.update_setting(
                "current_km", current_km
            )

            self.db.update_setting(
                "petrol_price", petrol_price
            )

            self.db.update_setting(
                "mileage", mileage
            )

            # Save next refuel target

            self.db.update_setting(
                "next_refuel_km",
                result["next_refuel_km"]
            )

            # Save history

            self.db.add_history(
                current_km,
                mode_mapping[mode],
                value,
                result
            )

            self.root.ids.next_refuel.text = (
                f"{result['next_refuel_km']:,.0f} KM"
            )

            self.root.ids.remaining.text = (
                f"{result['distance']:,.0f} KM additional range"
            )

            self.root.ids.result.text = (
                f"Fuel: {result['litres']:.2f} L\n"
                f"Range: {result['distance']:.0f} KM"
            )

            self.root.ids.fuel_value.text = ""

            self.show_message(
                "Fuel calculation saved successfully!"
            )

        except (ValueError, KeyError) as error:

            self.show_message(str(error))

    def open_history(self):

        self.load_history()

        self.root.current = "history"

    def load_history(self):

        history_screen = self.root.get_screen("history")

        history_list = self.root.ids.history_list

        history_list.clear_widgets()

        history = self.db.get_history()

        if not history:

            history_list.add_widget(
                Label(
                    text="No fuel history available.",
                    color=(1, 1, 1, 1),
                    size_hint_y=None,
                    height=dp(60)
                )
            )

            return

        for entry in history:

            record_id = entry[0]
            current_km = entry[1]
            mode = entry[2]
            input_value = entry[3]
            litres = entry[4]
            distance = entry[5]
            next_km = entry[6]
            created_at = entry[7]

            mode_labels = {
                "litres": "Litres",
                "price": "Price",
                "km": "Kilometres"
            }

            if mode == "litres":
                amount = f"{input_value:.2f} L"

            elif mode == "price":
                amount = f"₹{input_value:.2f}"

            else:
                amount = f"{input_value:.2f} KM"

            card = BoxLayout(
                orientation="vertical",
                padding=dp(12),
                spacing=dp(5),
                size_hint_y=None,
                height=dp(165)
            )

            with card.canvas.before:
                from kivy.graphics import Color, RoundedRectangle

                Color(0.12, 0.15, 0.20, 1)

                card.background = RoundedRectangle(
                    pos=card.pos,
                    size=card.size,
                    radius=[dp(10)]
                )

            def update_card(instance, value):
                instance.background.pos = instance.pos
                instance.background.size = instance.size

            card.bind(pos=update_card, size=update_card)

            details = (
                f"ENTRY #{record_id}  |  {created_at}\n"
                f"Current KM: {current_km:,.0f}\n"
                f"Mode: {mode_labels.get(mode, mode)}\n"
                f"Petrol added: {amount} ({litres:.2f} L)\n"
                f"Estimated range: {distance:,.0f} KM\n"
                f"Next refuel: {next_km:,.0f} KM"
            )

            card.add_widget(
                Label(
                    text=details,
                    color=(1, 1, 1, 1),
                    halign="left",
                    valign="middle",
                    font_size="13sp",
                    text_size=(None, None)
                )
            )

            history_list.add_widget(card)

    def go_home(self):

        self.root.current = "home"

    def show_message(self, message):

        popup = Popup(
            title="FuelMate",
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )

        popup.open()


if __name__ == "__main__":
    FuelMateApp().run()
