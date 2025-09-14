import os
import asyncio
import tempfile
from typing import Optional
from PyPDF2 import PdfReader
from docx import Document
from PIL import Image
import speech_recognition as sr
from pydub import AudioSegment
import moviepy.editor as mp
import openai
from app.core.config import settings


class FileProcessingService:
    """Service for processing various file types"""
    
    def __init__(self):
        self.openai_client = None
        if settings.openai_api_key:
            self.openai_client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
    
    async def process_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\\n"
            
            return text.strip()
            
        except Exception as e:
            return f"Error processing PDF: {str(e)}"
    
    async def process_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\\n"
            
            return text.strip()
            
        except Exception as e:
            return f"Error processing DOCX: {str(e)}"
    
    async def process_image(self, file_path: str) -> str:
        """Process image file (basic info and potential OCR)"""
        try:
            with Image.open(file_path) as img:
                info = f"Image dimensions: {img.size}\\n"
                info += f"Image format: {img.format}\\n"
                info += f"Image mode: {img.mode}\\n"
                
                # If OpenAI client is available, use GPT-4V for image description
                if self.openai_client:
                    try:
                        # Convert image to base64 for OpenAI Vision API
                        import base64
                        with open(file_path, "rb") as image_file:
                            image_data = base64.b64encode(image_file.read()).decode('utf-8')
                        
                        response = await self.openai_client.chat.completions.create(
                            model="gpt-4-vision-preview",
                            messages=[
                                {
                                    "role": "user",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "Please describe this image in detail."
                                        },
                                        {
                                            "type": "image_url",
                                            "image_url": {
                                                "url": f"data:image/jpeg;base64,{image_data}"
                                            }
                                        }
                                    ]
                                }
                            ],
                            max_tokens=500
                        )
                        
                        description = response.choices[0].message.content
                        info += f"\\nImage description: {description}"
                        
                    except Exception as vision_error:
                        info += f"\\nCould not generate image description: {str(vision_error)}"
                
                return info
                
        except Exception as e:
            return f"Error processing image: {str(e)}"
    
    async def process_audio(self, file_path: str) -> str:
        """Process audio file and extract text using speech recognition"""
        try:
            # Convert audio to WAV format if necessary
            audio_segment = AudioSegment.from_file(file_path)
            
            # Create temporary WAV file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_wav:
                audio_segment.export(temp_wav.name, format="wav")
                temp_wav_path = temp_wav.name
            
            try:
                # Initialize speech recognizer
                recognizer = sr.Recognizer()
                
                # Load audio file
                with sr.AudioFile(temp_wav_path) as source:
                    audio_data = recognizer.record(source)
                
                # Try OpenAI Whisper first if available
                if self.openai_client:
                    try:
                        with open(temp_wav_path, "rb") as audio_file:
                            transcript = await self.openai_client.audio.transcriptions.create(
                                model="whisper-1",
                                file=audio_file
                            )
                        return f"Audio transcription: {transcript.text}"
                    except Exception as whisper_error:
                        print(f"Whisper error: {whisper_error}")
                
                # Fallback to Google Speech Recognition
                try:
                    text = recognizer.recognize_google(audio_data)
                    return f"Audio transcription: {text}"
                except sr.UnknownValueError:
                    return "Could not understand audio"
                except sr.RequestError as e:
                    return f"Speech recognition service error: {str(e)}"
                
            finally:
                # Clean up temporary file
                if os.path.exists(temp_wav_path):
                    os.unlink(temp_wav_path)
                    
        except Exception as e:
            return f"Error processing audio: {str(e)}"
    
    async def process_video(self, file_path: str) -> str:
        """Process video file - extract audio and get basic info"""
        try:
            # Get video info
            video = mp.VideoFileClip(file_path)
            info = f"Video duration: {video.duration} seconds\\n"
            info += f"Video resolution: {video.size}\\n"
            info += f"Video FPS: {video.fps}\\n"
            
            # Extract audio from video
            if video.audio:
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
                    video.audio.write_audiofile(temp_audio.name, verbose=False, logger=None)
                    temp_audio_path = temp_audio.name
                
                try:
                    # Process extracted audio
                    audio_text = await self.process_audio(temp_audio_path)
                    info += f"\\n{audio_text}"
                finally:
                    # Clean up temporary audio file
                    if os.path.exists(temp_audio_path):
                        os.unlink(temp_audio_path)
            else:
                info += "\\nNo audio track found in video"
            
            video.close()
            return info
            
        except Exception as e:
            return f"Error processing video: {str(e)}"
    
    async def get_file_summary(self, content: str, file_type: str) -> str:
        """Generate a summary of the processed file content using LLM"""
        if not self.openai_client or not content:
            return content
        
        try:
            summary_prompt = f"""
            Please provide a concise summary of the following {file_type} content:
            
            {content[:3000]}  # Limit content to avoid token limits
            
            Summary should include:
            - Main topics or themes
            - Key information or data points
            - Overall purpose or message
            """
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that creates concise summaries of file content."},
                    {"role": "user", "content": summary_prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            summary = response.choices[0].message.content
            return f"File Summary:\\n{summary}\\n\\n--- Original Content ---\\n{content}"
            
        except Exception as e:
            return f"Summary generation failed: {str(e)}\\n\\n--- Original Content ---\\n{content}"