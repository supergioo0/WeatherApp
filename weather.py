from kivy.app import App
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
import requests
from datetime import datetime

api_key = 'YOUR API KEY FROM OpenWeatherMap'

class Screen1(Screen):
    def __init__(self, **kwargs):
        super(Screen1, self).__init__(**kwargs)
        
        layout = BoxLayout(orientation='vertical')

        title_label = Label(
            text='WeatherApp',
            font_size='50sp',
            size_hint_y=None,
            height=800,
            pos_hint={'center_x': 0.5}
        )
        layout.add_widget(title_label)

        self.user_input = TextInput(
            hint_text='Please enter a city like this: "Paris, FR"',
            multiline=False,
            size_hint=(None, None),
            width=500,
            height=100,
            font_size=18,
            pos_hint={'center_x': 0.5}
        )

        self.user_input.bind(on_text_validate=self.on_enter)
        layout.add_widget(self.user_input)
        
        self.add_widget(layout)
    
    def on_enter(self, instance=None):
        city = self.user_input.text
        if city:
            response = requests.get(
                f"https://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&appid={api_key}"
            )
            data = response.json()
            
            if data.get("cod") == 200:
                weather = data['weather'][0]['main']
                temp = data['main']['temp']
                weather_id = data['weather'][0]['id']
                
                screen2 = self.manager.get_screen('screen2')
                self.manager.get_screen('screen2').weather_label.text = (
                    f"The weather in {city} is: {weather}\nTemperature: {temp}°C"
                )
                if weather_id == 800:
                    self.manager.get_screen('screen2').weather_image.source = 'clear.png'
                elif 200 <= weather_id < 300:
                    self.manager.get_screen('screen2').weather_image.source = 'thunderstorm.png'
                elif 300 <= weather_id < 400:
                    self.manager.get_screen('screen2').weather_image.source = 'srain.png'
                elif 500 <= weather_id < 600:
                    self.manager.get_screen('screen2').weather_image.source = 'rain.png'
                elif 600 <= weather_id < 700:
                    self.manager.get_screen('screen2').weather_image.source = 'snow.png'
                elif 800 <= weather_id < 900:
                    self.manager.get_screen('screen2').weather_image.source = 'clouds.png'
                else:
                    self.manager.get_screen('screen2').weather_image.source = 'default.png'

            forecast_response = requests.get(
                f"https://api.openweathermap.org/data/2.5/forecast?q={city}&units=metric&appid={api_key}"
            )
            forecast_data = forecast_response.json()

            if forecast_data.get("cod") == "200":
                forecast_text = ""
                forecast_grid = self.manager.get_screen('screen2').forecast_grid
                forecast_grid.clear_widgets()

                for i in range(0, len(forecast_data['list']), 8):
                    forecast = forecast_data['list'][i]
                    temp = forecast['main']['temp']
                    description = forecast['weather'][0]['description']
                    dt_txt = datetime.strptime(forecast['dt_txt'], '%Y-%m-%d %H:%M:%S').strftime('%d-%m')
                    
                    forecast_label = Label(
                        text=f"{dt_txt}\n{description}\n{temp}°C",
                        size_hint=(None, None),
                        size=(150, 150),
                        font_size='14sp',
                        halign='center'
                    )
                    forecast_grid.add_widget(forecast_label)
                
            else:
                self.manager.get_screen('screen2').forecast_label.text = "Forecast not available."
            
            self.manager.transition = SlideTransition(direction="left")
            self.manager.current = 'screen2'

class Screen2(Screen):
    def __init__(self, **kwargs):
        super(Screen2, self).__init__(**kwargs)
        
        layout = FloatLayout()
        
        self.weather_label = Label(text='Weather info will appear here', size_hint=(None, None), size=(500, 100), font_size='20sp', pos_hint={'center_x': 0.55, 'top': 0.8})
        layout.add_widget(self.weather_label)
        
        self.weather_image = Image(
            source='default.png', 
            size_hint=(None, None), 
            size=(290, 290), 
            pos_hint={'center_x': 0.25, 'top': 0.95}
        )
        layout.add_widget(self.weather_image)
        
        self.forecast_grid = GridLayout(cols=5, size_hint=(None, None), size=(750, 150), pos_hint={'center_x': 0.5, 'top': 0.5})
        layout.add_widget(self.forecast_grid)
        
        self.back = Button(
            text='Back to Home', 
            on_press=self.go_back,
            size_hint=(None, None),
            width=300,
            height=100,
            font_size=18,
            pos_hint={'center_x': 0.5, 'bottom': 0.3}
        )
        layout.add_widget(self.back)
        self.add_widget(layout)
    
    def go_back(self, instance):
        self.manager.get_screen('screen1').user_input.text = ''
        self.manager.transition = SlideTransition(direction="right")
        self.manager.current = 'screen1'

class MyApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(Screen1(name='screen1'))
        sm.add_widget(Screen2(name='screen2'))
        return sm

if __name__ == '__main__':
    MyApp().run()