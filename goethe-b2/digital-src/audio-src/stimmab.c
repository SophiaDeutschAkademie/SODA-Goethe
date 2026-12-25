/* stimmab MODELL.onnx : je Zeile stdin eine WAV (16 kHz mono) -> Zeile mit dem Stimmabdruck */
#include <stdio.h>
#include <string.h>
#include "sherpa-onnx/c-api/c-api.h"
int main(int c,char**a){ SherpaOnnxSpeakerEmbeddingExtractorConfig k; memset(&k,0,sizeof k); k.model=a[1]; k.num_threads=2; k.provider="cpu"; const SherpaOnnxSpeakerEmbeddingExtractor*x=SherpaOnnxCreateSpeakerEmbeddingExtractor(&k); if(!x) return 1; int d=SherpaOnnxSpeakerEmbeddingExtractorDim(x); char z[4096];
 while(fgets(z,sizeof z,stdin)){ z[strcspn(z,"\r\n")]=0; const SherpaOnnxWave*w=SherpaOnnxReadWave(z); if(!w){puts("-");fflush(stdout);continue;} const SherpaOnnxOnlineStream*s=SherpaOnnxSpeakerEmbeddingExtractorCreateStream(x); SherpaOnnxOnlineStreamAcceptWaveform(s,w->sample_rate,w->samples,w->num_samples); SherpaOnnxOnlineStreamInputFinished(s); const float*v=SherpaOnnxSpeakerEmbeddingExtractorComputeEmbedding(x,s); for(int i=0;i<d;i++) printf("%.5f%c",v[i],i==d-1?'\n':' '); fflush(stdout); SherpaOnnxSpeakerEmbeddingExtractorDestroyEmbedding(v); SherpaOnnxDestroyOnlineStream(s); SherpaOnnxFreeWave(w);} return 0; }
