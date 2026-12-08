#include "microphone.h"

#include <windows.h>
#include <mmdeviceapi.h>
#include <endpointvolume.h>
#include <cstdio>

static IMMDeviceEnumerator* enumerator = nullptr;
static IMMDevice* device = nullptr;
static IAudioEndpointVolume* volume = nullptr;

static bool initialized = false;

int microphone_init(void)
{
    HRESULT hr = CoInitializeEx(
        nullptr,
        COINIT_APARTMENTTHREADED
    );

    if (FAILED(hr) && hr != RPC_E_CHANGED_MODE)
        return -1;

    hr = CoCreateInstance(
        __uuidof(MMDeviceEnumerator),
        nullptr,
        CLSCTX_ALL,
        IID_PPV_ARGS(&enumerator)
    );

    if (FAILED(hr))
        return -1;

    hr = enumerator->GetDefaultAudioEndpoint(
        eCapture,
        eCommunications,
        &device
    );

    if (FAILED(hr))
        return -1;

    hr = device->Activate(
        __uuidof(IAudioEndpointVolume),
        CLSCTX_ALL,
        nullptr,
        (void**)&volume
    );

    if (FAILED(hr))
        return -1;

    initialized = true;
    return 0;
}

int microphone_is_muted(void)
{
    if (!initialized)
        return -1;

    BOOL muted = FALSE;

    if (FAILED(volume->GetMute(&muted)))
        return -1;

    return muted ? 1 : 0;
}

int microphone_toggle(void)
{
    if (!initialized)
        return -1;

    BOOL muted = FALSE;

    if (FAILED(volume->GetMute(&muted)))
        return -1;

    HRESULT hr = volume->SetMute(!muted, nullptr);

    return FAILED(hr) ? -1 : 0;
}

void microphone_shutdown(void)
{
    if (volume) {
        volume->Release();
        volume = nullptr;
    }

    if (device) {
        device->Release();
        device = nullptr;
    }

    if (enumerator) {
        enumerator->Release();
        enumerator = nullptr;
    }

    if (initialized) {
        CoUninitialize();
        initialized = false;
    }
}