import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    Slide {
        Image {
            anchors.centerIn: parent
            width: Math.min(parent.width / 2, 180)
            height: width
            fillMode: Image.PreserveAspectFit
            source: "astra.svg"
        }
    }
}
