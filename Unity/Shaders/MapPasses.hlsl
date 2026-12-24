#ifndef YEOUIDO_MAP_PASSES_INCLUDED
#define YEOUIDO_MAP_PASSES_INCLUDED
// Depth, depth-normal and shadow passes shared by the Yeouido map shaders.
// The including shader declares UnityPerMaterial (with _BaseMap_ST, _BaseColor, _Cutoff) and _BaseMap first.
struct MapIn {
    float4 positionOS : POSITION;
    float3 normalOS : NORMAL;
    float2 uv : TEXCOORD0;
    half4 color : COLOR;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};
struct DepthV2F {
    float4 pos : SV_POSITION;
    float2 uv : TEXCOORD0;
    float3 n : TEXCOORD1;
    nointerpolation half leaf : TEXCOORD2;
    float3 ws : TEXCOORD3;
    UNITY_VERTEX_INPUT_INSTANCE_ID
    UNITY_VERTEX_OUTPUT_STEREO
};
// Same clip in every pass, so depth, shadow and color agree on the leaf outline.
void MapClip(float2 uv) {
    #if defined(_ALPHATEST_ON)
        clip(SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,uv).a*_BaseColor.a-_Cutoff);
    #endif
}
// See-through: dots away whatever stands between the camera and the character. YMSeeThrough sets the globals; radius 0 is off.
// Globals instead of a keyword, so the contour pass gains no variants. Shadows skip it: a hidden wall still casts.
float4 _YMSee;      // chest position, radius of the hole in meters at the character
float4 _YMSeeShape; // floor height, soft edge in meters, share that is removed in the middle
void MapSee(float3 ws,float4 pos) {
    if(_YMSee.w<=0) return;
    float3 toChest=_YMSee.xyz-_WorldSpaceCameraPos,ray=ws-_WorldSpaceCameraPos;
    float dist=length(toChest); float3 dir=toChest/max(dist,.001);
    float off=length(ray*(dist/max(dot(ray,dir),.001))-toChest);
    float2 side=ws.xz-_YMSee.xz;
    float nearer=-dot(side,dir.xz)*rsqrt(max(dot(dir.xz,dir.xz),.0001));
    // Floors, curbs and ramps up to 19 degrees stay. Things behind the character stay.
    float cut=(1-smoothstep(_YMSee.w-_YMSeeShape.y,_YMSee.w,off))*saturate(nearer/.6)*step(.3+.35*length(side),ws.y-_YMSeeShape.x);
    clip(frac(52.9829189*frac(dot(floor(pos.xy),float2(.06711056,.00583715))))-cut*_YMSeeShape.z);
}
DepthV2F DepthVertex(MapIn v) {
    DepthV2F o=(DepthV2F)0;
    UNITY_SETUP_INSTANCE_ID(v); UNITY_TRANSFER_INSTANCE_ID(v,o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
    o.ws=TransformObjectToWorld(v.positionOS.xyz);
    o.pos=TransformWorldToHClip(o.ws);
    o.uv=TRANSFORM_TEX(v.uv,_BaseMap);
    o.n=TransformObjectToWorldNormal(v.normalOS);
    o.leaf=v.color.b;
    return o;
}
half4 DepthFragment(DepthV2F i):SV_Target { MapClip(i.uv); MapSee(i.ws,i.pos); return 0; }
half4 ShadowFragment(DepthV2F i):SV_Target { MapClip(i.uv); return 0; }
half4 NormalsFragment(DepthV2F i,FRONT_FACE_TYPE front:FRONT_FACE_SEMANTIC):SV_Target {
    MapClip(i.uv); MapSee(i.ws,i.pos);
    float3 n=normalize(i.n)*lerp(IS_FRONT_VFACE(front,1.0,-1.0),1.0,i.leaf);
    #if defined(_GBUFFER_NORMALS_OCT)
        return half4(PackFloat2To888(saturate(PackNormalOctQuadEncode(n)*.5+.5)),0);
    #else
        return half4(n,0);
    #endif
}
float3 _LightDirection;
float3 _LightPosition;
DepthV2F ShadowVertex(MapIn v) {
    DepthV2F o=DepthVertex(v);
    float3 ws=TransformObjectToWorld(v.positionOS.xyz);
    float3 lightDir=_LightDirection;
    #if defined(_CASTING_PUNCTUAL_LIGHT_SHADOW)
        lightDir=normalize(_LightPosition-ws);
    #endif
    o.pos=ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(ws,o.n,lightDir)));
    return o;
}
// Main light shadow with the distance fade, as 0..1.
half MapCastShadow(float3 ws) {
    return lerp(SampleMainLightRealtimeShadow(TransformWorldToShadowCoord(ws,false),false),half(1),GetMainLightShadowFade(ws));
}
half MapLuma(half3 c) { return dot(c,half3(.225,.68,.095)); }
#endif
