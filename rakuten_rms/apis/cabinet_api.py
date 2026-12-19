"""R-Cabinet API 客户端（XML）。对应 C# CabinetAPI.cs。

端点前缀 https://api.rms.rakuten.co.jp/es/1.0/cabinet
响应经 parse_xml -> from_xml 映射为 dataclass；status NG 时抛 XmlStatusException。
"""

from __future__ import annotations

from typing import Iterable, Optional

from .._serialization import to_payload
from ..exceptions import XmlStatusException
from ..models import cabinet as m
from ..xml_codec import from_xml, parse_xml, to_xml

BASE = "https://api.rms.rakuten.co.jp/es/1.0/cabinet"


class CabinetAPIClient:
    def __init__(self, provider):
        self._transport = provider.get_xml_transport()

    def _get(self, endpoint: str, model: type, params: dict | None = None):
        text = self._transport.get(f"{BASE}/{endpoint}", params=params)
        data = parse_xml(text).to_dict() if text else {}
        self._check(data)
        return from_xml(model, data)

    def _post(self, endpoint: str, model: type, body: dict):
        text = self._transport.post(f"{BASE}/{endpoint}", xml_body=to_xml(body, root_tag="request"))
        data = parse_xml(text).to_dict() if text else {}
        self._check(data)
        return from_xml(model, data)

    @staticmethod
    def _check(data: dict) -> None:
        status = data.get("status") if isinstance(data, dict) else None
        if isinstance(status, dict) and str(status.get("systemStatus")).upper() == "NG":
            raise XmlStatusException(
                str(status.get("message") or "Cabinet API 返回 NG"), error=status, status=status
            )

    # ---- 查询 ----

    def get_usage(self) -> m.CabinetUsageGetResultModel:
        result = self._get("usage/get", m.GetUsageResult)
        return result.result

    def get_folders(self, offset: Optional[int] = None, limit: Optional[int] = None) -> m.FolderListResult:
        result = self._get("folders/get", m.GetFoldersResult, {"offset": offset, "limit": limit})
        self._check_result(result.result)
        return result.result

    def get_all_folders(self, page_size: int = 20) -> Iterable[m.FolderModel]:
        page = 1
        while True:
            res = self.get_folders(page, page_size)
            if not res or not res.folders or res.folderCount == 0:
                break
            yield from res.folders
            if res.folderCount < page_size or page * page_size >= (res.folderAllCount or 0):
                break
            page += 1

    def get_files(
        self, folder_id: int, offset: Optional[int] = None, limit: Optional[int] = None
    ) -> m.FileListResult:
        result = self._get("folder/files/get", m.GetFilesResult, {"folderId": folder_id, "offset": offset, "limit": limit})
        self._check_result(result.result)
        return result.result

    def get_all_files(self, folder_id: int, page_size: int = 20) -> Iterable[m.FileModel]:
        page = 1
        while True:
            res = self.get_files(folder_id, page, page_size)
            if not res or not res.files or res.fileCount == 0:
                break
            yield from res.files
            if res.fileCount < page_size or page * page_size >= (res.fileAllCount or 0):
                break
            page += 1

    def search_file(
        self,
        file_id: Optional[int] = None,
        file_path: Optional[str] = None,
        file_name: Optional[str] = None,
        folder_id: Optional[int] = None,
        folder_path: Optional[str] = None,
        offset: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> m.FileListResult:
        params = {
            "fileId": file_id, "filePath": file_path, "fileName": file_name,
            "folderId": folder_id, "folderpath": folder_path,
            "offset": offset, "limit": limit,
        }
        result = self._get("files/search", m.SearchFileResult, params)
        self._check_result(result.result)
        return result.result

    def search_all_files(
        self,
        file_id: Optional[int] = None,
        file_path: Optional[str] = None,
        file_name: Optional[str] = None,
        folder_id: Optional[int] = None,
        folder_path: Optional[str] = None,
    ) -> Iterable[m.FileModel]:
        page, page_size = 1, 20
        while True:
            res = self.search_file(file_id, file_path, file_name, folder_id, folder_path, page, page_size)
            if not res or not res.files or res.fileCount == 0:
                break
            yield from res.files
            if res.fileCount < page_size or page * page_size >= (res.fileAllCount or 0):
                break
            page += 1

    def get_files_in_trashbox(
        self, offset: Optional[int] = None, limit: Optional[int] = None
    ) -> m.FileListResult:
        result = self._get("trashbox/files/get", m.TrashboxFilesResult, {"offset": offset, "limit": limit})
        return result.result

    def get_all_files_in_trashbox(self, page_size: int = 20) -> Iterable[m.FileModel]:
        page = 1
        while True:
            res = self.get_files_in_trashbox(page, page_size)
            if not res or not res.files:
                break
            yield from res.files
            if (res.fileAllCount or 0) <= page * page_size:
                break
            page += 1

    # ---- 变更 ----

    def delete_file(self, file_id: int) -> int:
        body = {"fileDeleteRequest": {"file": {"fileId": file_id}}}
        result = self._post("file/delete", m.DeleteFileResult, body)
        return result.result.resultCode

    def revert_file_in_trashbox(self, file_id: int, folder_id: int) -> int:
        body = {"fileRevertRequest": {"file": {"fileId": file_id, "folderId": folder_id}}}
        result = self._post("trashbox/file/revert", m.RevertFileResult, body)
        return result.result.resultCode

    def insert_file(
        self,
        folder_id: int,
        file_name: str,
        file_bytes: bytes,
        file_path: Optional[str] = None,
        over_write: Optional[bool] = None,
        content_type: str = "image/png",
        upload_filename: str = "file.png",
    ) -> Optional[int]:
        """multipart 上传图片。C# 用 XmlSerializer 生成 xml 字段 + file 字段。"""
        file_info: dict = {"folderId": folder_id, "fileName": file_name}
        if file_path is not None:
            file_info["filePath"] = file_path
        if over_write is not None:
            file_info["overWrite"] = str(over_write).lower()
        xml_body = to_xml({"fileInsertRequest": {"file": file_info}}, root_tag="request", xml_declaration=False)
        text = self._transport.request(
            "POST",
            f"{BASE}/file/insert",
            files={"file": (upload_filename, file_bytes, content_type)},
            data={"file": upload_filename, "xml": xml_body + "\r\n"},
        )
        data = parse_xml(text).to_dict() if text else {}
        self._check(data)
        result = from_xml(m.InsertFileResult, data)
        return result.result.FileId if result.result else None

    def update_file(
        self,
        file_id: int,
        file_name: Optional[str] = None,
        file_bytes: Optional[bytes] = None,
        file_path: Optional[str] = None,
        content_type: str = "image/jpeg",
        upload_filename: str = "file.jpg",
    ) -> Optional[int]:
        if file_name is None and file_bytes is None and file_path is None:
            raise ValueError("file_name / file_bytes / file_path 至少要指定一个")
        file_info: dict = {"fileId": file_id}
        if file_name is not None:
            file_info["fileName"] = file_name
        if file_path is not None:
            file_info["filePath"] = file_path
        xml_body = to_xml({"fileUpdateRequest": {"file": file_info}}, root_tag="request", xml_declaration=False)
        files = {"file": (upload_filename, file_bytes, content_type)} if file_bytes else None
        text = self._transport.request(
            "POST", f"{BASE}/file/update",
            files=files,
            data={"file": upload_filename, "xml": xml_body},
        )
        data = parse_xml(text).to_dict() if text else {}
        self._check(data)
        result = from_xml(m.UpdateFileResult, data)
        return result.result.resultCode if result.result else None

    def create_folder(
        self, folder_name: str, directory_name: Optional[str] = None, upper_folder_id: Optional[int] = None
    ) -> Optional[int]:
        folder: dict = {"folderName": folder_name}
        if directory_name is not None:
            folder["directoryName"] = directory_name
        if upper_folder_id is not None:
            folder["upperFolderId"] = upper_folder_id
        body = {"folderInsertRequest": {"folder": folder}}
        result = self._post("folder/insert", m.CreateFolderResult, body)
        return result.result.FolderId if result.result else None

    @staticmethod
    def _check_result(result) -> None:
        if result is not None and getattr(result, "resultCode", None) not in (None, 0, "0"):
            raise XmlStatusException(f"Cabinet API resultCode={result.resultCode}", error=result)

    # ---- C# 原名别名 ----
    GetUsage = get_usage
    GetFolders = get_folders
    GetAllFolders = get_all_folders
    GetFiles = get_files
    GetAllFiles = get_all_files
    SearchFile = search_file
    SearchAllFiles = search_all_files
    DeleteFile = delete_file
    GetFilesInTrashbox = get_files_in_trashbox
    GetAllFilesInTrashbox = get_all_files_in_trashbox
    RevertFileInTrashbox = revert_file_in_trashbox
    InsertFile = insert_file
    UpdateFile = update_file
    CreateFolder = create_folder
