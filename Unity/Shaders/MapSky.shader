// Gradient sky dome. Drawn first (Background queue) so the character contour, which writes no depth, stays on top of it.
// A RenderSettings skybox is drawn after opaque objects and would erase that contour.
Shader "Yeouido/Map Sky"
{
    Properties
    {
        _Zenith("Top",Color)=(.42,.62,.88,1)
        _Middle("Middle",Color)=(.66,.80,.94,1)
        _Horizon("Horizon, same as fog",Color)=(.90,.88,.95,1)
        _SunGlow("Glow around the sun, alpha is amount",Color)=(1,.93,.90,.35)
        _MiddleHeight("Middle height",Range(.05,.8))=.32
    }
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Background" "Queue"="Background" "IgnoreProjector"="True"}
        Pass
        {
            Name "Sky"
            Tags {"LightMode"="UniversalForward"}
            Cull Off ZWrite Off ZTest LEqual
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex SkyVertex
            #pragma fragment SkyFragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _Zenith, _Middle, _Horizon, _SunGlow;
                float _MiddleHeight;
            CBUFFER_END
            struct SkyIn { float3 pos : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct SkyV2F { float4 pos : SV_POSITION; float3 dir : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            SkyV2F SkyVertex(SkyIn v) {
                SkyV2F o=(SkyV2F)0;
                UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.dir=normalize(v.pos);
                // Follows the camera, at half of the far plane.
                o.pos=TransformWorldToHClip(GetCameraPositionWS()+o.dir*_ProjectionParams.z*.5);
                return o;
            }
            half4 SkyFragment(SkyV2F i):SV_Target {
                float3 d=normalize(i.dir);
                float h=saturate(d.y);
                float3 c=lerp(_Horizon.rgb,_Middle.rgb,smoothstep(0,_MiddleHeight,h));
                c=lerp(c,_Zenith.rgb,smoothstep(_MiddleHeight*.6,1,h));
                float sun=saturate(dot(d,normalize(GetMainLight().direction)));
                c=lerp(c,_SunGlow.rgb,_SunGlow.a*pow(sun,6));
                // Half a step of dither against banding.
                c+=(InterleavedGradientNoise(i.pos.xy,0)-.5)/255.0;
                return half4(c,1);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
