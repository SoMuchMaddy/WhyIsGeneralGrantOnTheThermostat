#ifndef MICROPHONE_H
#define MICROPHONE_H

#ifdef __cplusplus
extern "C" {
#endif

	int microphone_init(void);
	int microphone_toggle(void);
	int microphone_is_muted(void);
	void microphone_shutdown(void);

#ifdef __cplusplus
}
#endif

#endif