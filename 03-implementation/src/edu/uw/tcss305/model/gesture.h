#ifndef GESTURE_H
#define GESTURE_H

#ifdef __cplusplus
extern "C" {
#endif

    typedef void (*ShushCallback)(void* user_data);

    int vision_run(
        const char* hand_model_path,
        const char* face_model_path,
        ShushCallback callback,
        void* user_data
    );

#ifdef __cplusplus
}
#endif

#endif