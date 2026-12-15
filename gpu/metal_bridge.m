#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <mach/mach.h>
#include "metal_bridge.h"

@interface MetalContextImpl : NSObject
@property(nonatomic, strong) id<MTLDevice> device;
@property(nonatomic, strong) id<MTLComputePipelineState> pipeline;
@property(nonatomic, strong) id<MTLBuffer> aBuffer;
@property(nonatomic, strong) id<MTLBuffer> bBuffer;
@property(nonatomic, strong) id<MTLBuffer> cBuffer;
@property(nonatomic, strong) id<MTLCommandQueue> queue;
@property(nonatomic) int n;
@property(nonatomic) double initSeconds;
@end

@implementation MetalContextImpl
@end

NSString *kernelSource(void) {
    return @"#include <metal_stdlib>\n"
            "using namespace metal;\n"
            "kernel void matrixMul(device const float *A [[buffer(0)]],\n"
            "                      device const float *B [[buffer(1)]],\n"
            "                      device float *C [[buffer(2)]],\n"
            "                      constant uint &N [[buffer(3)]],\n"
            "                      uint2 gid [[thread_position_in_grid]]) {\n"
            "    if (gid.x >= N || gid.y >= N) return;\n"
            "    float sum = 0.0f;\n"
            "    for (uint k = 0; k < N; k++) {\n"
            "        sum += A[gid.y * N + k] * B[k * N + gid.x];\n"
            "    }\n"
            "    C[gid.y * N + gid.x] = sum;\n"
            "}\n";
}

MetalContext MetalCreate(int n) {
    NSDate *started = [NSDate date];
    MetalContextImpl *ctx = [[MetalContextImpl alloc] init];
    ctx.device = MTLCreateSystemDefaultDevice();
    if (!ctx.device) return (__bridge_retained void *)ctx;
    ctx.queue = [ctx.device newCommandQueue];
    ctx.n = n;

    NSUInteger bytes = (NSUInteger)n * (NSUInteger)n * sizeof(float);
    ctx.aBuffer = [ctx.device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
    ctx.bBuffer = [ctx.device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
    ctx.cBuffer = [ctx.device newBufferWithLength:bytes options:MTLResourceStorageModeShared];

    NSError *error = nil;
    id<MTLLibrary> library = [ctx.device newLibraryWithSource:kernelSource()
                                                       options:nil
                                                         error:&error];
    if (!library) return (__bridge_retained void *)ctx;
    id<MTLFunction> function = [library newFunctionWithName:@"matrixMul"];
    ctx.pipeline = [ctx.device newComputePipelineStateWithFunction:function error:&error];
    ctx.initSeconds = -[started timeIntervalSinceNow];
    return (__bridge_retained void *)ctx;
}

int MetalRound(MetalContext handle, const float *a, const float *b, float *c,
               double *kernel_seconds) {
    MetalContextImpl *ctx = (__bridge MetalContextImpl *)handle;
    if (!ctx.device || !ctx.pipeline || !ctx.queue) return 0;

    NSUInteger bytes = (NSUInteger)ctx.n * (NSUInteger)ctx.n * sizeof(float);
    memcpy([ctx.aBuffer contents], a, bytes);
    memcpy([ctx.bBuffer contents], b, bytes);
    memset([ctx.cBuffer contents], 0, bytes);

    id<MTLCommandBuffer> command = [ctx.queue commandBuffer];
    id<MTLComputeCommandEncoder> encoder = [command computeCommandEncoder];
    [encoder setComputePipelineState:ctx.pipeline];
    [encoder setBuffer:ctx.aBuffer offset:0 atIndex:0];
    [encoder setBuffer:ctx.bBuffer offset:0 atIndex:1];
    [encoder setBuffer:ctx.cBuffer offset:0 atIndex:2];
    int n = ctx.n;
    [encoder setBytes:&n length:sizeof(n) atIndex:3];

    MTLSize threads = MTLSizeMake(16, 16, 1);
    MTLSize groups = MTLSizeMake((ctx.n + 15) / 16, (ctx.n + 15) / 16, 1);
    [encoder dispatchThreadgroups:groups threadsPerThreadgroup:threads];
    [encoder endEncoding];
    [command commit];
    [command waitUntilCompleted];

    if (command.error) return 0;
    memcpy(c, [ctx.cBuffer contents], bytes);
    *kernel_seconds = command.GPUEndTime - command.GPUStartTime;
    return 1;
}

void MetalDestroy(MetalContext handle) {
    MetalContextImpl *ctx = (__bridge_transfer MetalContextImpl *)handle;
    (void)ctx;
}

double MetalGetInitSeconds(MetalContext handle) {
    return ((__bridge MetalContextImpl *)handle).initSeconds;
}
