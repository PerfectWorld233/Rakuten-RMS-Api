"""R-Cabinet API 模型（XML）。对应 C# CabinetAPI/*。

字段 metadata:
  tag    -> XmlElement 名
  array  -> XmlArray 容器名
  item   -> XmlArrayItem 项名
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ..xml_codec import XmlNode


@dataclass
class XmlStatusModel:
    interfaceId: Optional[str] = field(default=None, metadata={"tag": "interfaceId"})
    systemStatus: Optional[str] = field(default=None, metadata={"tag": "systemStatus"})
    message: Optional[str] = field(default=None, metadata={"tag": "message"})
    requestId: Optional[str] = field(default=None, metadata={"tag": "requestId"})


@dataclass
class CabinetUsageGetResultModel:
    resultCode: Optional[int] = field(default=None, metadata={"tag": "resultCode"})
    MaxSpace: Optional[int] = field(default=None, metadata={"tag": "MaxSpace"})
    FolderMax: Optional[int] = field(default=None, metadata={"tag": "FolderMax"})
    FileMax: Optional[int] = field(default=None, metadata={"tag": "FileMax"})
    UseSpace: Optional[float] = field(default=None, metadata={"tag": "UseSpace"})
    AvailSpace: Optional[float] = field(default=None, metadata={"tag": "AvailSpace"})
    UseFolderCount: Optional[int] = field(default=None, metadata={"tag": "UseFolderCount"})
    AvailFolderCount: Optional[int] = field(default=None, metadata={"tag": "AvailFolderCount"})


@dataclass
class FileModel:
    FolderId: Optional[int] = field(default=None, metadata={"tag": "FolderId"})
    FolderName: Optional[str] = field(default=None, metadata={"tag": "FolderName"})
    FolderNode: Optional[int] = field(default=None, metadata={"tag": "FolderNode"})
    FolderPath: Optional[str] = field(default=None, metadata={"tag": "FolderPath"})
    FileId: Optional[int] = field(default=None, metadata={"tag": "FileId"})
    FileName: Optional[str] = field(default=None, metadata={"tag": "FileName"})
    FileUrl: Optional[str] = field(default=None, metadata={"tag": "FileUrl"})
    FilePath: Optional[str] = field(default=None, metadata={"tag": "FilePath"})
    FileType: Optional[int] = field(default=None, metadata={"tag": "FileType"})
    FileSize: Optional[float] = field(default=None, metadata={"tag": "FileSize"})
    FileWidth: Optional[int] = field(default=None, metadata={"tag": "FileWidth"})
    FileHeight: Optional[int] = field(default=None, metadata={"tag": "FileHeight"})
    FileAccessDate: Optional[str] = field(default=None, metadata={"tag": "FileAccessDate"})
    TimeStamp: Optional[str] = field(default=None, metadata={"tag": "TimeStamp"})


@dataclass
class FolderModel:
    FolderId: Optional[int] = field(default=None, metadata={"tag": "FolderId"})
    FolderName: Optional[str] = field(default=None, metadata={"tag": "FolderName"})
    FolderNode: Optional[int] = field(default=None, metadata={"tag": "FolderNode"})
    FolderPath: Optional[str] = field(default=None, metadata={"tag": "FolderPath"})
    FileCount: Optional[int] = field(default=None, metadata={"tag": "FileCount"})
    FileSize: Optional[float] = field(default=None, metadata={"tag": "FileSize"})
    TimeStamp: Optional[str] = field(default=None, metadata={"tag": "TimeStamp"})


@dataclass
class GetUsageResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[CabinetUsageGetResultModel] = field(
        default=None, metadata={"tag": "cabinetUsageGetResult"}
    )


@dataclass
class FolderListResult:
    resultCode: Optional[int] = field(default=None, metadata={"tag": "resultCode"})
    folderAllCount: Optional[int] = field(default=None, metadata={"tag": "folderAllCount"})
    folderCount: Optional[int] = field(default=None, metadata={"tag": "folderCount"})
    folders: Optional[list[FolderModel]] = field(
        default=None, metadata={"array": "folders", "item": "folder"}
    )


@dataclass
class GetFoldersResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[FolderListResult] = field(
        default=None, metadata={"tag": "cabinetFoldersGetResult"}
    )


@dataclass
class FileListResult:
    resultCode: Optional[int] = field(default=None, metadata={"tag": "resultCode"})
    fileAllCount: Optional[int] = field(default=None, metadata={"tag": "fileAllCount"})
    fileCount: Optional[int] = field(default=None, metadata={"tag": "fileCount"})
    files: Optional[list[FileModel]] = field(
        default=None, metadata={"array": "files", "item": "file"}
    )


@dataclass
class GetFilesResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[FileListResult] = field(
        default=None, metadata={"tag": "cabinetFolderFilesGetResult"}
    )


@dataclass
class SearchFileResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[FileListResult] = field(
        default=None, metadata={"tag": "cabinetFilesSearchResult"}
    )


@dataclass
class TrashboxFilesResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[FileListResult] = field(
        default=None, metadata={"tag": "cabinetTrashboxFilesGetResult"}
    )


@dataclass
class ResultCodeResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    resultCode: Optional[int] = field(default=None, metadata={"tag": "resultCode"})


@dataclass
class DeleteFileResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[ResultCodeResult] = field(
        default=None, metadata={"tag": "cabinetFileDeleteResult"}
    )


@dataclass
class RevertFileResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[ResultCodeResult] = field(
        default=None, metadata={"tag": "cabinetTrashboxFileRevertResult"}
    )


@dataclass
class InsertFileResultModel:
    resultCode: Optional[int] = field(default=None, metadata={"tag": "resultCode"})
    FileId: Optional[int] = field(default=None, metadata={"tag": "FileId"})


@dataclass
class InsertFileResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[InsertFileResultModel] = field(
        default=None, metadata={"tag": "cabinetFileInsertResult"}
    )


@dataclass
class UpdateFileResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[ResultCodeResult] = field(
        default=None, metadata={"tag": "cabinetFileUpdateResult"}
    )


@dataclass
class CreateFolderResultModel:
    resultCode: Optional[int] = field(default=None, metadata={"tag": "resultCode"})
    FolderId: Optional[int] = field(default=None, metadata={"tag": "FolderId"})


@dataclass
class CreateFolderResult:
    status: Optional[XmlStatusModel] = field(default=None, metadata={"tag": "status"})
    result: Optional[CreateFolderResultModel] = field(
        default=None, metadata={"tag": "cabinetFolderInsertResult"}
    )
