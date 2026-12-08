#include <stdio.h>
#include "microphone.h"
#include "gesture.h"

static void on_shush_detected(void* user_data)
{
    (void)user_data;

    if (microphone_toggle() != 0)
        printf("Failed to toggle microphone.\n");
    else
        printf("Microphone: %s\n",
            microphone_is_muted() ? "MUTED" : "UNMUTED");
}

int main(void)
{
    printf("=== ShushMute ===\n");

    if (microphone_init() != 0) {
        printf("Could not initialize Windows audio.\n");
        return 1;
    }

    printf("Microphone controller initialized.\n");
    printf("Starting camera...\n");
    printf("Press ESC in the camera window to quit.\n");

    int result = vision_run(
        "models/hand_landmarker.task",
        "models/face_landmarker.task",
        on_shush_detected,
        NULL
    );

    microphone_shutdown();

    printf("ShushMute closed.\n");

    return result;
}