
import os

from kivy.app import App
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.spinner import Spinner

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
                text: "BIKE SETTINGS"
                color: 0.7, 0.8, 0.9, 1
                size_hint_y: None
                height: "30dp"

            BoxLayout:
                size_hint_y: None
                height: "45dp"
                spacing: "8dp"

                Label:
                    text: "Current Odometer"
                    halign: "left"

                Label:
                    id: current_km_value
                    text: "0 KM"
                    size_hint_x: 0.7

                Button:
                    text: "✎"
                    size_hint_x: 0.25
                    on_release: app.edit_setting("current_km")

            BoxLayout:
                size_hint_y: None
                height: "45dp"
                spacing: "8dp"

                Label:
                    text: "Petrol Price"
                    halign: "left"

                Label:
                    id: petrol_price_value
                    text: "₹0/L"
                    size_hint_x: 0.7

                Button:
                    text: "✎"
                    size_hint_x: 0.25
                    on_release: app.edit_setting("petrol_price")

            BoxLayout:
                size_hint_y: None
                height: "45dp"

                Label:
                    text: "Bike Mileage"
                    halign: "left"

                Label:
                    id: mileage_value
                    text: "0 KM/L"

            Label:
                id: result
                text: ""
                color: 1, 1, 1, 1
                font_size: "15sp"
                size_hint_y: None
                height: "55dp"

            Widget:

            Button:
                text: "ADD FUEL"
                size_hint_y: None
                height: "55dp"
                background_normal: ""
                background_color: 0.1, 0.65, 0.4, 1
                on_release: app.start_fuel_entry()

            Button:
                text: "HISTORY"
                size_hint_y: None
                height: "50dp"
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

            Button:
                text: "BACK TO HOME"
                size_hint_y: None
                height: "50dp"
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

    # -------------------------
    # SETTINGS
    # -------------------------

    def load_settings(self):

        settings = self.db.get_settings()

        current_km = settings["current_km"]
        petrol_price = settings["petrol_price"]
        mileage = settings["mileage"]
        target = settings["next_refuel_km"]

        self.root.ids.current_km_value.text = (
            f"{current_km:,.0f} KM"
        )

        self.root.ids.petrol_price_value.text = (
            f"₹{petrol_price:.2f}/L"
        )

        self.root.ids.mileage_value.text = (
            f"{mileage:.1f} KM/L"
        )

        if target > 0:

            self.root.ids.next_refuel.text = (
                f"{target:,.0f} KM"
            )

        else:

            self.root.ids.next_refuel.text = "Not calculated"

    def edit_setting(self, setting_key):

        settings = self.db.get_settings()

        titles = {
            "current_km": "Edit Current Odometer",
            "petrol_price": "Edit Petrol Price"
        }

        current_value = settings[setting_key]

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(12)
        )

        value_input = TextInput(
            text=str(current_value),
            input_filter="float",
            multiline=False,
            size_hint_y=None,
            height=dp(45)
        )

        layout.add_widget(
            Label(
                text=titles[setting_key],
                size_hint_y=None,
                height=dp(35)
            )
        )

        layout.add_widget(value_input)

        buttons = BoxLayout(
            size_hint_y=None,
            height=dp(45),
            spacing=dp(10)
        )

        popup = Popup(
            title="FuelMate Settings",
            content=layout,
            size_hint=(0.88, None),
            height=dp(230),
            auto_dismiss=False
        )

        cancel_btn = Button(text="Cancel")
        save_btn = Button(text="Save")

        cancel_btn.bind(
            on_release=lambda *_: popup.dismiss()
        )

        save_btn.bind(
            on_release=lambda *_: self.save_setting_edit(
                popup,
                setting_key,
                value_input.text
            )
        )

        buttons.add_widget(cancel_btn)
        buttons.add_widget(save_btn)

        layout.add_widget(buttons)

        popup.open()

    def save_setting_edit(self, popup, setting_key, value):

        try:

            new_value = float(value)

            if setting_key == "current_km" and new_value < 0:
                raise ValueError("Odometer cannot be negative")

            if setting_key == "petrol_price" and new_value <= 0:
                raise ValueError("Petrol price must be positive")

            self.db.update_setting(
                setting_key,
                new_value
            )

            popup.dismiss()

            self.load_settings()

            self.show_message(
                "Settings updated successfully!"
            )

        except ValueError as error:

            self.show_message(str(error))

    # -------------------------
    # FUEL ENTRY FLOW
    # -------------------------

    def start_fuel_entry(self):

        settings = self.db.get_settings()

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(12)
        )

        layout.add_widget(
            Label(
                text="Enter your current odometer reading",
                size_hint_y=None,
                height=dp(40)
            )
        )

        odo_input = TextInput(
            text=str(settings["current_km"]),
            hint_text="Current KM",
            input_filter="float",
            multiline=False,
            size_hint_y=None,
            height=dp(48)
        )

        layout.add_widget(odo_input)

        buttons = BoxLayout(
            size_hint_y=None,
            height=dp(45),
            spacing=dp(10)
        )

        popup = Popup(
            title="Current Odometer",
            content=layout,
            size_hint=(0.9, None),
            height=dp(240),
            auto_dismiss=False
        )

        cancel_btn = Button(text="Cancel")
        continue_btn = Button(text="Continue")

        cancel_btn.bind(
            on_release=lambda *_: popup.dismiss()
        )

        continue_btn.bind(
            on_release=lambda *_: self.confirm_odometer(
                popup,
                odo_input.text
            )
        )

        buttons.add_widget(cancel_btn)
        buttons.add_widget(continue_btn)

        layout.add_widget(buttons)

        popup.open()

    def confirm_odometer(self, popup, value):

        try:

            current_km = float(value)

            if current_km < 0:
                raise ValueError("Invalid odometer reading")

            popup.dismiss()

            self.open_fuel_popup(current_km)

        except ValueError as error:

            self.show_message(str(error))

    def open_fuel_popup(self, current_km):

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(12)
        )

        layout.add_widget(
            Label(
                text=f"Odometer: {current_km:,.0f} KM",
                size_hint_y=None,
                height=dp(35)
            )
        )

        mode_spinner = Spinner(
            text="Litres",
            values=["Litres", "Price (₹)"],
            size_hint_y=None,
            height=dp(48)
        )

        layout.add_widget(mode_spinner)

        value_input = TextInput(
            hint_text="Enter fuel amount",
            input_filter="float",
            multiline=False,
            size_hint_y=None,
            height=dp(48)
        )

        layout.add_widget(value_input)

        buttons = BoxLayout(
            size_hint_y=None,
            height=dp(45),
            spacing=dp(10)
        )

        popup = Popup(
            title="Add Fuel",
            content=layout,
            size_hint=(0.9, None),
            height=dp(285),
            auto_dismiss=False
        )

        cancel_btn = Button(text="Cancel")
        calculate_btn = Button(text="Calculate")

        cancel_btn.bind(
            on_release=lambda *_: popup.dismiss()
        )

        calculate_btn.bind(
            on_release=lambda *_: self.calculate_fuel(
                current_km,
                mode_spinner.text,
                value_input.text,
                popup
            )
        )

        buttons.add_widget(cancel_btn)
        buttons.add_widget(calculate_btn)

        layout.add_widget(buttons)

        popup.open()

    def calculate_fuel(
        self,
        current_km,
        selected_mode,
        input_value,
        popup
    ):

        try:

            value = float(input_value)

            if value <= 0:
                raise ValueError("Enter a valid fuel amount")

            settings = self.db.get_settings()

            petrol_price = settings["petrol_price"]
            mileage = settings["mileage"]

            mode_mapping = {
                "Litres": "litres",
                "Price (₹)": "price"
            }

            mode = mode_mapping[selected_mode]

            calculator = FuelCalculator(
                petrol_price,
                mileage
            )

            result = calculator.calculate(
                current_km,
                mode,
                value
            )

            # Save current odometer

            self.db.update_setting(
                "current_km",
                current_km
            )

            # Save next refuel target

            self.db.update_setting(
                "next_refuel_km",
                result["next_refuel_km"]
            )

            # Save fuel history

            self.db.add_history(
                current_km,
                mode,
                value,
                result
            )

            popup.dismiss()

            self.load_settings()

            self.root.ids.result.text = (
                f"Fuel: {result['litres']:.2f} L\n"
                f"Range: {result['distance']:.0f} KM"
            )

            self.show_message(
                "Fuel entry saved successfully!"
            )

        except (ValueError, KeyError) as error:

            self.show_message(str(error))

    # -------------------------
    # HISTORY
    # -------------------------

    def open_history(self):

        self.load_history()

        self.root.current = "history"

    def load_history(self):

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
                    font_size="13sp"
                )
            )

            history_list.add_widget(card)

    # -------------------------
    # NAVIGATION / MESSAGES
    # -------------------------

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
