# main.py - Versione corretta
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.progressbar import ProgressBar
from kivy.clock import Clock
from kivy.utils import platform

import yt_dlp
import os
import threading
from functools import partial

class YouTubeDownloaderApp(App):
    def build(self):
        # Layout principale
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Titolo
        title = Label(
            text='YouTube Audio Downloader',
            size_hint=(1, 0.15),
            font_size='20sp',
            bold=True
        )
        main_layout.add_widget(title)
        
        # Input per URL
        self.url_input = TextInput(
            hint_text='Inserisci URL del video YouTube',
            multiline=False,
            size_hint=(1, 0.15),
            font_size='14sp'
        )
        main_layout.add_widget(self.url_input)
        
        # Bottone download
        self.download_btn = Button(
            text='Scarica MP3',
            size_hint=(1, 0.15),
            font_size='16sp',
            background_color=(0.2, 0.7, 0.3, 1)
        )
        self.download_btn.bind(on_press=self.start_download)
        main_layout.add_widget(self.download_btn)
        
        # Progress bar
        self.progress_bar = ProgressBar(
            max=100,
            value=0,
            size_hint=(1, 0.1)
        )
        main_layout.add_widget(self.progress_bar)
        
        # Label per stato
        self.status_label = Label(
            text='Pronto per scaricare',
            size_hint=(1, 0.15),
            font_size='14sp'
        )
        main_layout.add_widget(self.status_label)
        
        # Label per info file
        self.info_label = Label(
            text='',
            size_hint=(1, 0.3),
            font_size='12sp'
        )
        main_layout.add_widget(self.info_label)
        
        return main_layout
    
    def get_download_path(self):
        """Ottiene il percorso di download"""
        if platform == 'android':
            from android.storage import primary_external_storage_path
            download_path = os.path.join(
                primary_external_storage_path(), 
                'Download', 
                'YouTube_MP3'
            )
        else:
            download_path = os.path.join(
                os.path.expanduser('~'), 
                'Downloads', 
                'YouTube_MP3'
            )
        
        if not os.path.exists(download_path):
            os.makedirs(download_path)
        
        return download_path
    
    def progress_hook(self, d):
        """Hook per aggiornare la progress bar"""
        if d['status'] == 'downloading':
            try:
                # Gestione percentuale
                if '_percent_str' in d:
                    percent = d['_percent_str'].replace('%', '').strip()
                    percent_num = float(percent)
                elif 'downloaded_bytes' in d and 'total_bytes' in d:
                    percent_num = (d['downloaded_bytes'] / d['total_bytes']) * 100
                else:
                    percent_num = 0
                    
                Clock.schedule_once(
                    partial(self.update_progress, percent_num), 0
                )
            except Exception as e:
                print(f"Errore in progress_hook: {e}")
                
        elif d['status'] == 'finished':
            Clock.schedule_once(
                partial(self.update_status, 'Conversione in MP3...'), 0
            )
    
    def update_progress(self, value, dt):
        """Aggiorna la progress bar"""
        self.progress_bar.value = value
        self.status_label.text = f'Download: {value:.1f}%'
    
    def update_status(self, text, dt):
        """Aggiorna lo stato"""
        self.status_label.text = text
    
    def clean_url(self, url):
        """Pulisce l'URL rimuovendo parametri playlist"""
        # Rimuove parametri playlist dall'URL
        if 'youtube.com/watch?v=' in url:
            video_id = url.split('v=')[1].split('&')[0]
            return f'https://www.youtube.com/watch?v={video_id}'
        elif 'youtu.be/' in url:
            video_id = url.split('youtu.be/')[1].split('?')[0]
            return f'https://www.youtube.com/watch?v={video_id}'
        return url
    
    def download_audio(self, url):
        """Scarica l'audio"""
        try:
            # Pulisce l'URL
            clean_url = self.clean_url(url)
            print(f"URL pulito: {clean_url}")
            
            download_path = self.get_download_path()
            
            ydl_opts = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': os.path.join(download_path, '%(title)s.%(ext)s'),
                'progress_hooks': [self.progress_hook],
                'noplaylist': True,  # IMPORTANTE: Scarica solo il video, non la playlist
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Ottieni info del video
                Clock.schedule_once(
                    partial(self.update_status, 'Recupero informazioni...'), 0
                )
                
                info = ydl.extract_info(clean_url, download=False)
                title = info.get('title', 'Unknown')
                duration = info.get('duration', 0)
                
                # Aggiorna info
                Clock.schedule_once(
                    partial(self.update_info, title, duration), 0
                )
                
                # Scarica
                Clock.schedule_once(
                    partial(self.update_status, 'Download in corso...'), 0
                )
                ydl.download([clean_url])
                
                # Completato
                Clock.schedule_once(
                    partial(self.download_complete, title, download_path), 0
                )
                
        except Exception as e:
            print(f"Errore durante il download: {e}")
            Clock.schedule_once(
                partial(self.download_error, str(e)), 0
            )
    
    def update_info(self, title, duration, dt):
        """Aggiorna info video"""
        minutes, seconds = divmod(duration, 60)
        self.info_label.text = f'Titolo: {title}\nDurata: {minutes}:{seconds:02d}'
    
    def download_complete(self, title, path, dt):
        """Download completato"""
        self.progress_bar.value = 100
        self.status_label.text = '✅ Download completato!'
        self.info_label.text += f'\n\nFile salvato in:\n{path}'
        self.download_btn.disabled = False
        self.url_input.text = ''  # Pulisce il campo input
    
    def download_error(self, error, dt):
        """Gestione errori"""
        self.status_label.text = f'❌ Errore: {error[:100]}...'
        self.progress_bar.value = 0
        self.download_btn.disabled = False
    
    def start_download(self, instance):
        """Avvia il download"""
        url = self.url_input.text.strip()
        
        if not url:
            self.status_label.text = '⚠️ Inserisci un URL valido!'
            return
        
        if 'youtube.com' not in url and 'youtu.be' not in url:
            self.status_label.text = '⚠️ URL non valido. Usa un link YouTube!'
            return
        
        # Reset UI
        self.download_btn.disabled = True
        self.progress_bar.value = 0
        self.status_label.text = 'Preparazione download...'
        self.info_label.text = ''
        
        # Avvia in thread
        thread = threading.Thread(target=self.download_audio, args=(url,))
        thread.daemon = True
        thread.start()

if __name__ == '__main__':
    YouTubeDownloaderApp().run()