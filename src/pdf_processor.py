import fitz
from fitz import Page
from paddleocr import PaddleOCR
import asyncio
from typing import Callable,List

ocr = PaddleOCR

async def make_thread(func:Callable,**kwargs):
    result = await asyncio.to_thread(func,**kwargs)
    return result

class PdfProcessor:
    async def is_image_based(self,pdf_bytes):
        doc = await make_thread(fitz.open,stream=pdf_bytes,file_type="pdf")
        page = doc[0]
        text = page.get_text()
        if not text.strip():
            return True,page
        else:
            return False,text
        
    async def convert_to_image(self,pdf_bytes:bytes):
        image_based,content = await self.is_image_based(pdf_bytes=pdf_bytes)
        if image_based == False:
            return False
        page:Page = content
        pix = await make_thread(page.get_pixmap,dpi=200)
        image_bytes = pix.tobytes("png")
        return image_bytes

    async def process_image_to_text(self,image_bytes:bytes):
        result = ocr.predict(image_bytes)
        page_result = result[0]

        

    async def extract_data(self):
        pass