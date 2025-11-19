from fastapi import HTTPException, status

UserNotFoundException = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND, 
    detail="Пользователь ненайденн"
)

FileNotFoundException = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND, 
    detail="Файл ненайденн"
)

DiskResourceAlreadyExistsException = HTTPException(
    status_code=status.HTTP_409_CONFLICT, 
    detail="Файл с таким именем уже существует"
)
# yadisk.exceptions.PathExistsError: Ресурс "disk:/SharedFile/1/Qv2ray-v2.7.0-linux-x64.AppImage" уже существует. | Error description: Resource "disk:/SharedFile/1/Qv2ray-v2.7.0-linux-x64.AppImage" already exists. | Error code: DiskResourceAlreadyExistsError | Status code: 409