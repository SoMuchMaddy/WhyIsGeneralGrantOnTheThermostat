#include "gesture.h"

#include <opencv2/opencv.hpp>

#include <mediapipe/framework/formats/image.h>
#include <mediapipe/framework/formats/image_frame.h>

#include <mediapipe/tasks/cc/core/base_options.h>
#include <mediapipe/tasks/cc/vision/core/running_mode.h>

#include <mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker.h>
#include <mediapipe/tasks/cc/vision/face_landmarker/face_landmarker.h>

#include <chrono>
#include <cmath>
#include <cstring>
#include <iostream>
#include <memory>

using namespace mediapipe;
using namespace mediapipe::tasks::vision;

static double distance2d(
    float x1, float y1,
    float x2, float y2)
{
    return std::sqrt(
        (x2 - x1) * (x2 - x1) +
        (y2 - y1) * (y2 - y1)
    );
}

static Image make_mediapipe_image(const cv::Mat& frame)
{
    cv::Mat rgb;

    cv::cvtColor(frame, rgb, cv::COLOR_BGR2RGB);

    auto image_frame = std::make_shared<ImageFrame>(
        ImageFormat::SRGB,
        rgb.cols,
        rgb.rows,
        ImageFrame::kDefaultAlignmentBoundary
    );

    for (int y = 0; y < rgb.rows; ++y) {
        std::memcpy(
            image_frame->MutablePixelData() +
            y * image_frame->WidthStep(),
            rgb.ptr(y),
            rgb.cols * 3
        );
    }

    return Image(image_frame);
}

static bool detect_shush(
    const hand_landmarker::HandLandmarkerResult& hand,
    const face_landmarker::FaceLandmarkerResult& face)
{
    if (hand.hand_landmarks.empty() ||
        face.face_landmarks.empty())
        return false;

    const auto& h = hand.hand_landmarks[0].landmarks;
    const auto& f = face.face_landmarks[0].landmarks;

    if (h.size() < 21 || f.size() < 455)
        return false;

    // Index finger landmarks.
    const auto& index_tip = h[8];
    const auto& index_pip = h[6];
    const auto& index_mcp = h[5];

    // Face landmarks around the mouth.
    const auto& upper_lip = f[13];
    const auto& lower_lip = f[14];

    // Face width, using the outer cheek landmarks.
    const auto& left_cheek = f[234];
    const auto& right_cheek = f[454];

    float mouth_x = (upper_lip.x + lower_lip.x) * 0.5f;
    float mouth_y = (upper_lip.y + lower_lip.y) * 0.5f;

    float face_width = distance2d(
        left_cheek.x, left_cheek.y,
        right_cheek.x, right_cheek.y
    );

    if (face_width <= 0.001f)
        return false;

    // Distance between index fingertip and mouth.
    float mouth_distance = distance2d(
        index_tip.x,
        index_tip.y,
        mouth_x,
        mouth_y
    );

    // The finger must point upward.
    bool points_up =
        index_tip.y < index_pip.y &&
        index_pip.y < index_mcp.y;

    // Check that the finger is approximately vertical.
    float vertical_distance =
        index_mcp.y - index_tip.y;

    float horizontal_distance =
        std::abs(index_mcp.x - index_tip.x);

    bool vertical =
        vertical_distance > 0.001f &&
        horizontal_distance < vertical_distance * 0.35f;

    // The fingertip must be near the lips.
    bool touches_lips =
        mouth_distance < face_width * 0.16f;

    return points_up && vertical && touches_lips;
}

extern "C" int vision_run(
    const char* hand_model_path,
    const char* face_model_path,
    ShushCallback callback,
    void* user_data)
{
    // Configure hand detector.
    auto hand_options =
        std::make_unique<hand_landmarker::HandLandmarkerOptions>();

    hand_options->base_options.model_asset_path = hand_model_path;
    hand_options->running_mode = core::RunningMode::VIDEO;
    hand_options->num_hands = 2;

    auto hand_result =
        hand_landmarker::HandLandmarker::Create(
            std::move(hand_options)
        );

    if (!hand_result.ok()) {
        std::cerr << "Hand detector initialization failed: "
            << hand_result.status() << std::endl;
        return 1;
    }

    auto hand_detector = std::move(hand_result.value());

    // Configure face detector.
    auto face_options =
        std::make_unique<face_landmarker::FaceLandmarkerOptions>();

    face_options->base_options.model_asset_path = face_model_path;
    face_options->running_mode = core::RunningMode::VIDEO;
    face_options->num_faces = 1;

    auto face_result =
        face_landmarker::FaceLandmarker::Create(
            std::move(face_options)
        );

    if (!face_result.ok()) {
        std::cerr << "Face detector initialization failed: "
            << face_result.status() << std::endl;
        return 1;
    }

    auto face_detector = std::move(face_result.value());

    // Open webcam.
    cv::VideoCapture camera(0);

    if (!camera.isOpened()) {
        std::cerr << "Could not open webcam." << std::endl;
        return 1;
    }

    camera.set(cv::CAP_PROP_FRAME_WIDTH, 640);
    camera.set(cv::CAP_PROP_FRAME_HEIGHT, 480);

    int consecutive_detected = 0;
    int consecutive_missing = 0;

    bool armed = true;
    bool gesture_active = false;

    auto start_time =
        std::chrono::steady_clock::now();

    std::cout << "Gesture detector running." << std::endl;

    while (true) {
        cv::Mat frame;

        if (!camera.read(frame) || frame.empty())
            break;

        auto now =
            std::chrono::steady_clock::now();

        int64_t timestamp =
            std::chrono::duration_cast<std::chrono::milliseconds>(
                now - start_time
            ).count();

        Image image = make_mediapipe_image(frame);

        auto hands = hand_detector->DetectForVideo(
            image,
            timestamp
        );

        auto faces = face_detector->DetectForVideo(
            image,
            timestamp
        );

        if (!hands.ok() || !faces.ok()) {
            std::cerr << "Landmark detection error." << std::endl;
            break;
        }

        bool detected = detect_shush(
            hands.value(),
            faces.value()
        );

        if (detected) {
            consecutive_detected++;
            consecutive_missing = 0;
        }
        else {
            consecutive_missing++;
            consecutive_detected = 0;
        }

        // Require 3 frames before triggering.
        if (armed && consecutive_detected >= 3) {
            gesture_active = true;
            armed = false;

            if (callback)
                callback(user_data);
        }

        // Require 5 frames without the gesture before rearming.
        if (!armed && consecutive_missing >= 5) {
            armed = true;
            gesture_active = false;
        }

        // Preview.
        std::string status;

        if (gesture_active)
            status = "SHUSH DETECTED";
        else
            status = "Waiting for shush...";

        cv::putText(
            frame,
            status,
            cv::Point(20, 35),
            cv::FONT_HERSHEY_SIMPLEX,
            0.8,
            gesture_active
            ? cv::Scalar(0, 255, 0)
            : cv::Scalar(255, 255, 255),
            2
        );

        cv::imshow("ShushMute", frame);

        if (cv::waitKey(1) == 27)
            break;
    }

    camera.release();
    cv::destroyAllWindows();

    hand_detector->Close();
    face_detector->Close();

    return 0;
}