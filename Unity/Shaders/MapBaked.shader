// Original Yeouido map: baked texture x Radiance vertex color, as in Yeouido/CityDay.
// The defaults reproduce that result. Fog follows the scene, grading and live shadows are opt-in.
Shader "Yeouido/Map Baked"
{
    Properties
    {
        [MainTexture] _BaseMap("Baked surface",2D)="white"{}
        [MainColor] _BaseColor("Tint",Color)=(1,1,1,1)
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Culling",Float)=2
        [Header(Grading)]
        _Exposure("Exposure in stops",Range(-1.5,1.5))=0
        _Saturation("Saturation",Range(0,1.5))=1
        _Contrast("Contrast around mid gray",Range(.5,1.5))=1
        _Lift("Haze color, alpha is amount",Color)=(.80,.80,.90,0)
        _FogStrength("Scene fog",Range(0,1))=1
        [Header(Live main light shadow)]
        _ShadowStrength("Shadow strength",Range(0,1))=0
        _ShadowTint("Shadow multiplier",Color)=(.84,.76,.86,1)
        _CastSoftness("Shadow band blend",Range(.02,.5))=.25
        _BakedRange("No shadow below, full above. Radiance XY, final color ZW",Vector)=(.25,.7,0,.01)
        [HideInInspector] _Cutoff("Cutoff",Float)=0
    }
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DistanceFog.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST, _BaseColor, _Lift, _ShadowTint, _BakedRange;
            float _Cull, _Exposure, _Saturation, _Contrast, _FogStrength, _ShadowStrength, _CastSoftness, _Cutoff;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        #include "MapPasses.hlsl"
        ENDHLSL
        Pass
        {
            Name "MapForward"
            Tags {"LightMode"="UniversalForward"}
            Cull [_Cull] ZWrite On ZTest LEqual
            HLSLPROGRAM
            #pragma vertex ColorVertex
            #pragma fragment ColorFragment
            #pragma multi_compile_fragment _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            struct V2F {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 ws : TEXCOORD1;
                half3 radiance : COLOR;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            V2F ColorVertex(MapIn v) {
                V2F o=(V2F)0;
                UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.ws=TransformObjectToWorld(v.positionOS.xyz);
                o.pos=TransformWorldToHClip(o.ws);
                o.uv=TRANSFORM_TEX(v.uv,_BaseMap);
                // GammaToLinearSpace of UnityCG, which the original shader applies to the vertex color.
                half3 c=v.color.rgb;
                o.radiance=c*(c*(c*0.305306011h+0.682171111h)+0.012522878h);
                return o;
            }
            half4 ColorFragment(V2F i):SV_Target {
                MapSee(i.ws,i.pos);
                float3 color=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb*i.radiance*_BaseColor.rgb;
                // Shade only what the bake left lit. Baked shadow is already dark and stays as it is.
                float lit=smoothstep(_BakedRange.x,max(_BakedRange.y,_BakedRange.x+.001),MapLuma(i.radiance))
                         *smoothstep(_BakedRange.z,max(_BakedRange.w,_BakedRange.z+.001),MapLuma(color));
                float cast=smoothstep(.5-_CastSoftness,.5+_CastSoftness,MapCastShadow(i.ws));
                color*=lerp(1.0.xxx,_ShadowTint.rgb,(1-cast)*lit*_ShadowStrength);
                color*=exp2(_Exposure);
                color=max(0.0,lerp(MapLuma(color).xxx,color,_Saturation));
                color=max(0.0,(color-.18)*_Contrast+.18);
                color=lerp(color,_Lift.rgb,_Lift.a);
                color=lerp(color,BlendDistanceFog(color,i.pos),_FogStrength);
                return half4(color,1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster"
            Tags {"LightMode"="ShadowCaster"}
            Cull [_Cull] ZWrite On ZTest LEqual ColorMask 0
            HLSLPROGRAM
            #pragma vertex ShadowVertex
            #pragma fragment ShadowFragment
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags {"LightMode"="DepthOnly"}
            Cull [_Cull] ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex DepthVertex
            #pragma fragment DepthFragment
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals"
            Tags {"LightMode"="DepthNormals"}
            Cull [_Cull] ZWrite On
            HLSLPROGRAM
            #pragma vertex DepthVertex
            #pragma fragment NormalsFragment
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT
            ENDHLSL
        }
    }
    Fallback Off
}
