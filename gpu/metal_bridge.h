#ifndef METAL_BRIDGE_H
#define METAL_BRIDGE_H

typedef void *MetalContext;

MetalContext MetalCreate(int n);
int MetalRound(MetalContext ctx, const float *a, const float *b, float *c,
               double *kernel_seconds);
void MetalDestroy(MetalContext ctx);
double MetalGetInitSeconds(MetalContext ctx);

#endif
