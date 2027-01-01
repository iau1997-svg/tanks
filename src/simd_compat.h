// Apple's <simd/simd.h> on a Mac; the same few functions through clang vector extensions elsewhere (needs clang, not gcc).
#pragma once
#if defined(__APPLE__) && !defined(FORCE_COMPAT)
#include <simd/simd.h>
#else
#include <cmath>
typedef float simd_float3 __attribute__((ext_vector_type(3)));
typedef float simd_float2 __attribute__((ext_vector_type(2)));
static inline simd_float3 simd_make_float3(float a,float b,float c){simd_float3 v={a,b,c};return v;}
static inline simd_float2 simd_make_float2(float a,float b){simd_float2 v={a,b};return v;}
static inline float simd_dot(simd_float3 a,simd_float3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float simd_dot(simd_float2 a,simd_float2 b){return a.x*b.x+a.y*b.y;}
static inline simd_float3 simd_cross(simd_float3 a,simd_float3 b){return simd_make_float3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float simd_length(simd_float3 a){return sqrtf(simd_dot(a,a));}
static inline float simd_length(simd_float2 a){return sqrtf(simd_dot(a,a));}
static inline simd_float3 simd_normalize(simd_float3 a){return a*(1.f/simd_length(a));}
static inline float mn_(float a,float b){return a<b?a:b;} static inline float mx_(float a,float b){return a>b?a:b;}
static inline simd_float3 simd_min(simd_float3 a,simd_float3 b){return simd_make_float3(mn_(a.x,b.x),mn_(a.y,b.y),mn_(a.z,b.z));}
static inline simd_float3 simd_max(simd_float3 a,simd_float3 b){return simd_make_float3(mx_(a.x,b.x),mx_(a.y,b.y),mx_(a.z,b.z));}
static inline float simd_reduce_max(simd_float3 a){return mx_(a.x,mx_(a.y,a.z));}
static inline float simd_reduce_min(simd_float3 a){return mn_(a.x,mn_(a.y,a.z));}
#endif
