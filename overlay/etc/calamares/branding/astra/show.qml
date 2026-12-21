import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    Slide {
        Column {
            anchors.centerIn: parent
            spacing: 18
            width: parent.width * 0.86
            Image {
                anchors.horizontalCenter: parent.horizontalCenter
                width: Math.min(parent.width / 3, 116)
                height: width
                fillMode: Image.PreserveAspectFit
                source: "astra.svg"
            }
            Text {
                width: parent.width
                wrapMode: Text.WordWrap
                horizontalAlignment: Text.AlignHCenter
                font.pixelSize: 16
                color: palette.text
                text: Qt.locale().name.indexOf("tr") === 0
                    ? "Kurulum bitince bilgisayarı kapat. Sanal makinede ISO’yu optik sürücüden çıkar ve sanal diski bağlı bırak."
                    : "Shut down after installation. In a virtual machine, remove the ISO from the optical drive and leave the virtual disk attached."
            }
        }
        SystemPalette { id: palette }
    }
}
