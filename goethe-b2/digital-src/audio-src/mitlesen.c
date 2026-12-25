/* mitlesen MODELLORDNER : liest von stdin je Zeile "Pfad.wav" (16 kHz mono PCM16), schreibt je Zeile JSON mit Text, Token und Zeiten */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "sherpa-onnx/c-api/c-api.h"
int main(int argc,char**argv){ char e[600],d[600],j[600],t[600]; const char*m=argv[1]; snprintf(e,600,"%s/encoder.int8.onnx",m); snprintf(d,600,"%s/decoder.int8.onnx",m); snprintf(j,600,"%s/joiner.int8.onnx",m); snprintf(t,600,"%s/tokens.txt",m);
 SherpaOnnxOfflineRecognizerConfig c; memset(&c,0,sizeof c); c.feat_config.sample_rate=16000; c.feat_config.feature_dim=80; c.model_config.transducer.encoder=e; c.model_config.transducer.decoder=d; c.model_config.transducer.joiner=j; c.model_config.tokens=t; c.model_config.num_threads=2; c.model_config.provider="cpu"; c.model_config.model_type="nemo_transducer"; c.decoding_method="greedy_search";
 const SherpaOnnxOfflineRecognizer*r=SherpaOnnxCreateOfflineRecognizer(&c); if(!r){fprintf(stderr,"kein Erkenner\n");return 1;} char z[4096];
 while(fgets(z,sizeof z,stdin)){ z[strcspn(z,"\r\n")]=0; if(!*z) continue; const SherpaOnnxWave*w=SherpaOnnxReadWave(z); if(!w){printf("{\"text\":null}\n");fflush(stdout);continue;} const SherpaOnnxOfflineStream*s=SherpaOnnxCreateOfflineStream(r); SherpaOnnxAcceptWaveformOffline(s,w->sample_rate,w->samples,w->num_samples); SherpaOnnxDecodeOfflineStream(r,s); const char*js=SherpaOnnxGetOfflineStreamResultAsJson(s); printf("%s\n",js); fflush(stdout); SherpaOnnxDestroyOfflineStreamResultJson(js); SherpaOnnxDestroyOfflineStream(s); SherpaOnnxFreeWave(w);} SherpaOnnxDestroyOfflineRecognizer(r); return 0; }
