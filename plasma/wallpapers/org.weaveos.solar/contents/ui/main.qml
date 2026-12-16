import QtQuick
import QtCore
import Qt.labs.folderlistmodel
import org.kde.plasma.plasmoid

WallpaperItem {
    FolderListModel {
        id: frames
        folder: StandardPaths.writableLocation(StandardPaths.GenericDataLocation) + "/timewall/current"
        nameFilters: ["*.png"]
        showDirs: false
        onStatusChanged: updateFrame()
        onCountChanged: updateFrame()
        function updateFrame() {
            if (count === 1)
                currentImage.source = get(0, "fileUrl")
        }
    }

    Image {
        id: currentImage
        anchors.fill: parent
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
        retainWhileLoading: true
    }
}
