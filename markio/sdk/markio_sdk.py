"""
Markio SDK Module

This module provides a unified interface for parsing various document formats to Markdown.
It supports PDF, DOCX, HTML, EPUB, and image files with automatic format detection.
"""

import logging
import os
from pathlib import Path
from typing import Any, Dict, Optional

import httpx

from markio.parsers.doc_parser import doc_parse_main
from markio.parsers.docx_parser import docx_parse_main
from markio.parsers.epub_parser import epub_parse_main
from markio.parsers.html_parser import html_parse_main
from markio.parsers.image_parser import image_parse_main
from markio.parsers.pdf_parser import pdf_parse_main
from markio.parsers.pdf_parser_vlm import pdf_parse_vlm_main
from markio.parsers.ppt_parser import ppt_parse_main
from markio.parsers.pptx_parser import pptx_parse_main
from markio.parsers.url_parser import url_parse_main
from markio.parsers.xlsx_parser import xlsx_parse_main

logger = logging.getLogger(__name__)


class MarkioSDK:
    """
    Markio SDK - A unified interface for parsing various document formats to Markdown.

    This SDK provides a simple and consistent way to parse different document formats
    into Markdown format. It supports multiple file types including:
    - PDF (with OCR and VLM support)
    - DOCX (Microsoft Word)
    - DOC (Microsoft Word - legacy format)
    - PPTX (Microsoft PowerPoint)
    - PPT (Microsoft PowerPoint - legacy format)
    - XLSX (Microsoft Excel)
    - HTML
    - URLs
    - EPUB
    - Images

    All parsers preserve the document structure, formatting, and content while converting
    to clean, readable Markdown.
    """

    def __init__(
        self,
        output_dir: str = "outputs",
        api_base_url: Optional[str] = None,
        token: Optional[str] = None,
        timeout_seconds: int = 180,
    ):
        """
        Initialize the Markio SDK.

        Args:
            output_dir (str): Base directory for saving parsed content and extracted assets.
                            Defaults to "outputs".
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        resolved_base_url = api_base_url or os.getenv("MARKIO_API_BASE_URL") or ""
        self.api_base_url = resolved_base_url.strip().rstrip("/")
        self.token = (token or os.getenv("MARKIO_API_TOKEN") or "").strip()
        self.timeout_seconds = timeout_seconds

    def _auth_headers(self) -> Dict[str, str]:
        if not self.token:
            return {}
        return {"Authorization": f"Bearer {self.token}"}

    async def _remote_parse_file(
        self,
        endpoint: str,
        *,
        file_path: str,
        data: Dict[str, Any],
    ) -> Dict[str, Any]:
        full_url = f"{self.api_base_url}{endpoint}"
        file_name = Path(file_path).name
        file_content = Path(file_path).read_bytes()
        files = {"file": (file_name, file_content, "application/octet-stream")}
        payload = {k: v for k, v in data.items() if v is not None}

        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            response = await client.post(
                full_url,
                data=payload,
                files=files,
                headers=self._auth_headers(),
            )
            response.raise_for_status()
            body = response.json()
        return {
            "content": body.get("parsed_content", ""),
            "file_name": Path(file_path).stem,
            "output_path": str(self.output_dir / Path(file_path).stem),
        }

    async def _remote_parse_url(
        self,
        *,
        url: str,
        save_parsed_content: bool,
    ) -> Dict[str, Any]:
        full_url = f"{self.api_base_url}/v1/parse_url"
        params = {
            "url": url,
            "save_parsed_content": str(save_parsed_content).lower(),
        }
        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            response = await client.post(
                full_url,
                params=params,
                headers=self._auth_headers(),
            )
            response.raise_for_status()
            body = response.json()
        return {
            "content": body.get("parsed_content", ""),
            "file_name": url.replace("://", "_").replace("/", "_"),
            "output_path": str(self.output_dir / url.replace("://", "_").replace("/", "_")),
        }

    async def parse_pdf(
        self,
        file_path: str,
        parse_method: str = "auto",
        lang: str = "ch",
        save_parsed_content: bool = False,
        save_middle_content: bool = False,
        start_page: int = 0,
        end_page: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Parse a PDF file to Markdown format.

        Args:
            file_path (str): Path to the PDF file
            parse_method (str): Parsing method - "auto", "ocr", or "txt"
            lang (str): OCR/document language hint
            save_parsed_content (bool): Whether to save parsed content
            save_middle_content (bool): Whether to save intermediate processing results
            start_page (int): First page to parse (0-based)
            end_page (int): Last page to parse (inclusive)

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_pdf_file",
                file_path=file_path,
                data={
                    "parse_method": parse_method,
                    "lang": lang,
                    "save_parsed_content": str(save_parsed_content).lower(),
                    "save_middle_content": str(save_middle_content).lower(),
                    "start_page": start_page,
                    "end_page": end_page,
                },
            )

        output_path = str(self.output_dir / Path(file_path).stem)

        markdown_content = await pdf_parse_main(
            resource_path=file_path,
            parse_method=parse_method,
            lang=lang,
            save_parsed_content=save_parsed_content,
            save_middle_content=save_middle_content,
            output_dir=str(self.output_dir),
            start_page=start_page,
            end_page=end_page,
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": output_path,
        }

    async def parse_pdf_vlm(
        self,
        file_path: str,
        save_parsed_content: bool = False,
        save_middle_content: bool = False,
        start_page: int = 0,
        end_page: Optional[int] = None,
        server_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Parse a PDF file to Markdown format using VLM (Vision Language Model) backend.

        This method provides advanced PDF parsing capabilities using VLM technology,
        which is particularly effective for complex document layouts and mixed content.

        Args:
            file_path (str): Path to the PDF file
            save_parsed_content (bool): Whether to save parsed content
            save_middle_content (bool): Whether to save intermediate processing results
            start_page (int): First page to parse (0-based)
            end_page (int): Last page to parse (inclusive)
            server_url (str): Server URL for http-client backend (required when using vlm-http-client or hybrid-http-client engine).

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_pdf_file",
                file_path=file_path,
                data={
                    "parse_method": "auto",
                    "save_parsed_content": str(save_parsed_content).lower(),
                    "save_middle_content": str(save_middle_content).lower(),
                    "start_page": start_page,
                    "end_page": end_page,
                },
            )

        output_path = str(self.output_dir / Path(file_path).stem)

        markdown_content = await pdf_parse_vlm_main(
            resource_path=file_path,
            save_parsed_content=save_parsed_content,
            save_middle_content=save_middle_content,
            output_dir=str(self.output_dir),
            start_page=start_page,
            end_page=end_page,
            server_url=server_url,
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": output_path,
        }

    async def parse_docx(
        self,
        file_path: str,
        save_parsed_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse a DOCX file to Markdown format.

        Args:
            file_path (str): Path to the DOCX file
            save_parsed_content (bool): Whether to save parsed content (images will be automatically extracted when True)

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_docx_file",
                file_path=file_path,
                data={"save_parsed_content": str(save_parsed_content).lower()},
            )

        markdown_content = await docx_parse_main(
            resource_path=file_path,
            save_parsed_content=save_parsed_content,
            output_dir=str(self.output_dir),
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": str(self.output_dir / Path(file_path).stem),
        }

    async def parse_doc(
        self,
        file_path: str,
        save_parsed_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse a DOC file to Markdown format.

        This method converts DOC files to DOCX using LibreOffice and then parses them.

        Args:
            file_path (str): Path to the DOC file
            save_parsed_content (bool): Whether to save parsed content (images will be automatically extracted when True)

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_doc_file",
                file_path=file_path,
                data={"save_parsed_content": str(save_parsed_content).lower()},
            )

        markdown_content = await doc_parse_main(
            resource_path=file_path,
            save_parsed_content=save_parsed_content,
            output_dir=str(self.output_dir),
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": str(self.output_dir / Path(file_path).stem),
        }

    async def parse_pptx(
        self,
        file_path: str,
        save_parsed_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse a PPTX file to Markdown format.

        Args:
            file_path (str): Path to the PPTX file
            save_parsed_content (bool): Whether to save parsed content (images will be automatically extracted when True)

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_pptx_file",
                file_path=file_path,
                data={"save_parsed_content": str(save_parsed_content).lower()},
            )

        markdown_content = await pptx_parse_main(
            resource_path=file_path,
            save_parsed_content=save_parsed_content,
            output_dir=str(self.output_dir),
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": str(self.output_dir / Path(file_path).stem),
        }

    async def parse_ppt(
        self,
        file_path: str,
        save_parsed_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse a PPT file to Markdown format.

        This method converts PPT files to PPTX using LibreOffice and then parses them.

        Args:
            file_path (str): Path to the PPT file
            save_parsed_content (bool): Whether to save parsed content (images will be automatically extracted when True)

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_ppt_file",
                file_path=file_path,
                data={"save_parsed_content": str(save_parsed_content).lower()},
            )

        markdown_content = await ppt_parse_main(
            resource_path=file_path,
            save_parsed_content=save_parsed_content,
            output_dir=str(self.output_dir),
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": str(self.output_dir / Path(file_path).stem),
        }

    async def parse_xlsx(
        self,
        file_path: str,
        save_parsed_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse an XLSX file to Markdown format.

        Args:
            file_path (str): Path to the XLSX file
            save_parsed_content (bool): Whether to save parsed content (images will be automatically extracted when True)

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_xlsx_file",
                file_path=file_path,
                data={"save_parsed_content": str(save_parsed_content).lower()},
            )

        markdown_content = await xlsx_parse_main(
            resource_path=file_path,
            save_parsed_content=save_parsed_content,
            output_dir=str(self.output_dir),
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": str(self.output_dir / Path(file_path).stem),
        }

    async def parse_html(
        self,
        file_path: str,
        save_parsed_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse an HTML file to Markdown format.

        Args:
            file_path (str): Path to the HTML file
            save_parsed_content (bool): Whether to save parsed content (images will be automatically extracted when True)

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_html_file",
                file_path=file_path,
                data={"save_parsed_content": str(save_parsed_content).lower()},
            )

        markdown_content = await html_parse_main(
            resource_path=file_path,
            save_parsed_content=save_parsed_content,
            output_dir=str(self.output_dir),
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": str(self.output_dir / Path(file_path).stem),
        }

    async def parse_url(
        self,
        url: str,
        save_parsed_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse a URL to Markdown format.

        Args:
            url (str): URL to parse
            save_parsed_content (bool): Whether to save parsed content (images will be automatically extracted when True)

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_url(
                url=url,
                save_parsed_content=save_parsed_content,
            )

        markdown_content = await url_parse_main(
            url=url,
            save_parsed_content=save_parsed_content,
            output_dir=str(self.output_dir),
        )

        return {
            "content": markdown_content,
            "file_name": url.replace("://", "_").replace("/", "_"),
            "output_path": str(
                self.output_dir / url.replace("://", "_").replace("/", "_")
            ),
        }

    async def parse_epub(
        self,
        file_path: str,
        save_parsed_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse an EPUB file to Markdown format.

        Args:
            file_path (str): Path to the EPUB file
            save_parsed_content (bool): Whether to save parsed content (images will be automatically extracted when True)

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_epub_file",
                file_path=file_path,
                data={"save_parsed_content": str(save_parsed_content).lower()},
            )

        markdown_content = await epub_parse_main(
            resource_path=file_path,
            save_parsed_content=save_parsed_content,
            output_dir=str(self.output_dir),
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": str(self.output_dir / Path(file_path).stem),
        }

    async def parse_image(
        self,
        file_path: str,
        save_parsed_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse an image file to extract text using OCR.

        Args:
            file_path (str): Path to the image file
            save_parsed_content (bool): Whether to save parsed content

        Returns:
            Dict containing parsed content and metadata
        """
        if self.api_base_url:
            return await self._remote_parse_file(
                "/v1/parse_image_file",
                file_path=file_path,
                data={"save_parsed_content": str(save_parsed_content).lower()},
            )

        markdown_content = await image_parse_main(
            resource_path=file_path,
            save_parsed_content=save_parsed_content,
            output_dir=str(self.output_dir),
        )

        return {
            "content": markdown_content,
            "file_name": Path(file_path).stem,
            "output_path": str(self.output_dir / Path(file_path).stem),
        }
