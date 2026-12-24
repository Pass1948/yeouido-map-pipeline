// Toon surface for the Yeouido map. Same light band, shadow multiplier, key tint and contour rule as Denia/Character Toon.
// Vertex color (linear data): R occlusion (1 = none), G contour width (0 = no contour), B leaf mask, A unused.
// Optional surface map (_NMR): normal in RG, metal in B, roughness in A. Off by default; materials without the keyword render as before.
Shader "Yeouido/Map Toon"
{
    Properties
    {
        [Header(Surface)]
        [MainTexture] _BaseMap("Base RGB, alpha for cutout",2D)="white"{}
        [MainColor] _BaseColor("Base multiplier",Color)=(1,1,1,1)
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Culling",Float)=2
        [Toggle(_ALPHATEST_ON)] _AlphaClip("Cutout",Float)=0
        _Cutoff("Cutoff",Range(0,1))=.5
        [Header(Light)]
        _ShadowTint("Shadow multiplier",Color)=(.84,.76,.86,1)
        _Threshold("Band location",Range(-1,1))=.09
        _Softness("Band blend",Range(.005,.8))=.15
        _AmbientFill("Form left in shadow",Range(0,1))=.29
        _CastSoftness("Cast shadow band blend",Range(.02,.5))=.25
        _LightInfluence("Main light tint",Range(0,1))=.27
        _Exposure("Exposure in stops",Range(-1.5,1.5))=0
        _Saturation("Base saturation",Range(0,1.5))=1
        _ExtraLightGain("Additional light gain",Range(0,2))=.5
        [Header(Surface detail map)]
        [Toggle(_NMR)] _UseNmr("Use normal, metal and roughness map",Float)=0
        [NoScaleOffset] _NmrMap("Normal RG, metal B, roughness A (linear)",2D)="gray"{}
        _NormalStrength("Normal strength",Range(0,2))=1
        _NormalBand("Detail in the light band",Range(0,1))=.4
        _GlossGain("Toon highlight amount",Range(0,2))=.5
        _GlossSharp("Toon highlight edge",Range(.02,.5))=.14
        _MetalGain("Metal sky and ground tone",Range(0,1))=.6
        [Toggle(_DECAL)] _Decal("Soft decal, opacity from base alpha",Float)=0
        [Header(Occlusion)]
        _OcclusionTint("Occlusion multiplier",Color)=(.70,.64,.78,1)
        _VertexAO("Vertex R amount",Range(0,1))=.8
        _ScreenAO("Screen space amount",Range(0,1))=.7
        [Header(Leaves by vertex B)]
        _LeafSoftness("Leaf band blend",Range(.005,.8))=.35
        _LeafGlow("Light through leaves",Range(0,1))=.18
        _LeafFlat("Blend toward the average leaf color",Range(0,1))=.5
        _LeafPush("Card to card shadow skip in meters",Range(0,2))=.6
        [Header(Rim)]
        _RimColor("Rim color",Color)=(1,.93,.97,1)
        _RimPower("Rim falloff",Range(.6,12))=4
        _RimGain("Rim amount",Range(0,1))=.05
        [Header(Emission)]
        [Toggle(_EMISSION)] _UseEmission("Emission",Float)=0
        [NoScaleOffset] _EmissionMap("Emission map",2D)="white"{}
        [HDR] _EmissionColor("Emission color",Color)=(0,0,0,1)
        [Header(Glass)]
        [Toggle(_GLASS)] _Glass("Glass reflection",Float)=0
        _GlassSky("Reflected sky",Color)=(.62,.78,.93,1)
        _GlassHorizon("Reflected horizon",Color)=(.93,.89,.94,1)
        _GlassGain("Reflection amount",Range(0,1))=.45
        _GlassStreak("Diagonal streaks",Range(0,1))=.12
        _GlassAlpha("Opacity facing the camera",Range(0,1))=1
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend("Source blend",Float)=1
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend("Destination blend",Float)=0
        [ToggleUI] _ZWrite("Depth write",Float)=1
        [Header(Contour)]
        _InkColor("Contour tint",Color)=(.44,.22,.35,1)
        _InkWidth("Contour at 1080p",Range(0,4))=1.2
        _InkMix("Base color in ink",Range(0,1))=.75
        _InkOpacity("Contour density",Range(0,1))=.8
        _InkPush("Push behind the surface in meters",Range(0,.2))=.03
        _InkNear("Full width until meters",Float)=5
        _InkFar("Gone at meters",Float)=45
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
            float4 _BaseMap_ST, _BaseColor, _ShadowTint, _OcclusionTint, _RimColor, _EmissionColor;
            float4 _GlassSky, _GlassHorizon, _InkColor;
            float _Cull, _AlphaClip, _Cutoff, _Threshold, _Softness, _AmbientFill, _CastSoftness, _LightInfluence;
            float _Exposure, _ExtraLightGain, _VertexAO, _ScreenAO, _LeafSoftness, _LeafGlow, _LeafFlat, _LeafPush, _Saturation, _RimPower, _RimGain;
            float _UseEmission, _Glass, _GlassGain, _GlassStreak, _GlassAlpha, _SrcBlend, _DstBlend, _ZWrite;
            float _InkWidth, _InkMix, _InkOpacity, _InkPush, _InkNear, _InkFar;
            float _UseNmr, _NormalStrength, _NormalBand, _GlossGain, _GlossSharp, _MetalGain, _Decal;
        CBUFFER_END
        TEXTURE2D(_BaseMap);     SAMPLER(sampler_BaseMap);
        TEXTURE2D(_EmissionMap); SAMPLER(sampler_EmissionMap);
        TEXTURE2D(_NmrMap);
        #include "MapPasses.hlsl"
        // Base color after grading. A low mip is the local average, which calms petals and leaves without changing their outline.
        float3 MapBase(float2 uv,float leaf) {
            float3 c=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,uv).rgb;
            c=lerp(c,SAMPLE_TEXTURE2D_LOD(_BaseMap,sampler_BaseMap,uv,6).rgb,_LeafFlat*leaf)*_BaseColor.rgb;
            return max(0.0,lerp(MapLuma(c).xxx,c,_Saturation));
        }
        ENDHLSL
        Pass
        {
            // Unlike the character, the map contour writes depth. Surfaces and sky drawn later must not erase it.
            Name "Contour"
            Tags {"LightMode"="SRPDefaultUnlit"}
            Cull Front ZWrite On ZTest LEqual
            HLSLPROGRAM
            #pragma vertex InkVertex
            #pragma fragment InkFragment
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            struct InkV2F {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float2 widthLeaf : TEXCOORD1;
                float3 ws : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            InkV2F InkVertex(MapIn v) {
                InkV2F o=(InkV2F)0;
                UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 ws=TransformObjectToWorld(v.positionOS.xyz);
                float4 p=TransformWorldToHClip(ws);
                float2 screen=max(_ScaledScreenParams.xy,1.0);
                float2 pn=mul((float3x3)UNITY_MATRIX_VP,TransformObjectToWorldNormal(v.normalOS)).xy*screen;
                pn*=rsqrt(max(dot(pn,pn),0.00001));
                float width=_InkWidth*saturate(v.color.g)*clamp(screen.y/1080.0,.72,2.6);
                width*=1-smoothstep(_InkNear,max(_InkFar,_InkNear+.01),p.w);
                float projected=abs(UNITY_MATRIX_P._m11)*screen.y/max(.0001,p.w);
                // A line thinner than a pixel breaks into dashes. It stays one pixel wide and gets lighter instead.
                float ink=width;
                width=width>.001 ? max(width,1.0) : 0;
                p.xy+=pn*width*2.0*p.w/screen;
                float3 vs=TransformWorldToView(ws);
                // Further back than the character's shell: map parts touch each other, and a shallow shell shows as dashes along those contacts.
                vs.z-=max(_InkPush,2.0*width/max(projected,1));
                float4 back=mul(UNITY_MATRIX_P,float4(vs,1));
                p.z=back.z*p.w/max(back.w,0.0001);
                o.pos=p; o.ws=ws; o.widthLeaf=float2(ink,v.color.b);
                o.uv=TRANSFORM_TEX(v.uv,_BaseMap);
                return o;
            }
            half4 InkFragment(InkV2F i):SV_Target {
                // Width can change inside one triangle, so it is cut per pixel.
                clip(i.widthLeaf.x-.05);
                MapClip(i.uv); MapSee(i.ws,i.pos);
                float3 base=MapBase(i.uv,i.widthLeaf.y);
                float3 ink=lerp(_InkColor.rgb,base*_InkColor.rgb,_InkMix);
                return half4(BlendDistanceFog(lerp(base*_ShadowTint.rgb,ink,_InkOpacity*saturate(i.widthLeaf.x))*exp2(_Exposure),i.pos),1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "MapForward"
            Tags {"LightMode"="UniversalForward"}
            Cull [_Cull] ZWrite [_ZWrite] ZTest LEqual Blend [_SrcBlend] [_DstBlend]
            HLSLPROGRAM
            #pragma vertex ColorVertex
            #pragma fragment ColorFragment
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma shader_feature_local_fragment _EMISSION
            #pragma shader_feature_local_fragment _GLASS
            #pragma shader_feature_local_fragment _NMR
            #pragma shader_feature_local_fragment _DECAL
            #pragma multi_compile_fragment _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            struct V2F {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 ws : TEXCOORD1;
                float3 n : TEXCOORD2;
                half4 color : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };
            V2F ColorVertex(MapIn v) {
                V2F o=(V2F)0;
                UNITY_SETUP_INSTANCE_ID(v); UNITY_TRANSFER_INSTANCE_ID(v,o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.ws=TransformObjectToWorld(v.positionOS.xyz);
                o.pos=TransformWorldToHClip(o.ws);
                o.n=TransformObjectToWorldNormal(v.normalOS);
                o.uv=TRANSFORM_TEX(v.uv,_BaseMap);
                o.color=v.color;
                return o;
            }
            float3 ExtraLight(Light l,float3 N,float leaf) {
                float ndl=dot(N,l.direction);
                float band=smoothstep(_Threshold-_Softness,_Threshold+_Softness,lerp(ndl,ndl*.5+.5,leaf*.5));
                return l.color*min(l.distanceAttenuation,4.0)*l.shadowAttenuation*band;
            }
            #if defined(_NMR)
            // Tangent frame from screen derivatives, so trim meshes need no tangents and mirrored UVs stay correct.
            float3 DetailNormal(float3 N,float3 ws,float2 uv,float2 rg) {
                float3 px=ddx(ws),py=ddy(ws); float2 ux=ddx(uv),uy=ddy(uv);
                float det=ux.x*uy.y-uy.x*ux.y;
                float s=det<0 ? -1.0 : 1.0;
                float3 T=(px*uy.y-py*ux.y)*s,B=(py*ux.x-px*uy.x)*s;
                T-=N*dot(N,T); B-=N*dot(N,B);
                T*=rsqrt(max(dot(T,T),1e-20)); B*=rsqrt(max(dot(B,B),1e-20));
                float2 t=(rg*2-1)*_NormalStrength;
                return normalize(N+T*t.x+B*t.y);
            }
            #endif
            half4 ColorFragment(V2F i,FRONT_FACE_TYPE front:FRONT_FACE_SEMANTIC):SV_Target {
                UNITY_SETUP_INSTANCE_ID(i); UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                MapClip(i.uv); MapSee(i.ws,i.pos);
                float leaf=saturate(i.color.b);
                float3 base=MapBase(i.uv,leaf);
                // Leaf cards keep the normal of their clump on both sides.
                float3 N=SafeNormalize(i.n)*lerp(IS_FRONT_VFACE(front,1.0,-1.0),1.0,leaf);
                float3 V=GetWorldSpaceNormalizeViewDir(i.ws);
                InputData inputData=(InputData)0;
                inputData.positionWS=i.ws; inputData.normalWS=N; inputData.viewDirectionWS=V;
                inputData.normalizedScreenSpaceUV=GetNormalizedScreenSpaceUV(i.pos);
                Light key=GetMainLight();
                float3 L=dot(key.direction,key.direction)<.001 ? normalize(float3(.43,.59,.68)) : normalize(key.direction);
                float3 keyColor=key.color.rgb/max(.001,MapLuma(key.color.rgb));
                float energy=saturate(.5*MapLuma(key.color.rgb));
                float3 ambientKey=lerp(1.0.xxx,clamp(keyColor,.7,1.26)*(.86+.21*energy),_LightInfluence);
                float ndl=dot(N,L);
                #if defined(_NMR)
                    float4 nmr=SAMPLE_TEXTURE2D(_NmrMap,sampler_BaseMap,i.uv);
                    float3 D=DetailNormal(N,i.ws,i.uv,nmr.rg);
                    float relief=dot(D,L)-ndl;
                    ndl+=relief*_NormalBand;
                #endif
                float width=max(lerp(_Softness,_LeafSoftness,leaf),fwidth(ndl)*.60);
                float band=smoothstep(_Threshold-width,_Threshold+width,ndl);
                float occ=saturate(ndl*.5+.5);
                float cast=smoothstep(.5-_CastSoftness,.5+_CastSoftness,MapCastShadow(i.ws+L*_LeafPush*leaf));
                // A cast shadow lands on the same shade level as the unlit side of the band.
                float light=lerp(band*cast,occ,_AmbientFill);
                #if defined(_NMR)
                    // Sides of seams and bolts that turn from the light drop a part of the way to the shade level, also on lit flat faces.
                    light*=1-_NormalBand*(1-smoothstep(-.42,-.04,relief));
                #endif
                float ssao=GetScreenSpaceAmbientOcclusion(inputData.normalizedScreenSpaceUV,false).indirectAmbientOcclusion;
                float ao=lerp(1.0,saturate(i.color.r),_VertexAO)*lerp(1.0,smoothstep(.25,.95,ssao),_ScreenAO*(1-leaf));
                float3 color=base*lerp(_ShadowTint.rgb,1.0.xxx,light)*lerp(_OcclusionTint.rgb,1.0.xxx,ao)*ambientKey;
                color+=base*_LeafGlow*leaf*cast*pow(saturate(dot(-L,V)*.5+.5),3);
                float fres=pow(1-saturate(dot(N,V)),_RimPower);
                color+=_RimColor.rgb*fres*smoothstep(-.18,.8,ndl+.28)*_RimGain*lerp(.35,1,cast);
                #if defined(_NMR)
                    float gloss=1-nmr.a;
                    float3 mirrorDir=reflect(-V,D);
                    color*=lerp(1.0,lerp(.84,1.14,smoothstep(-.25,.45,mirrorDir.y)),nmr.b*_MetalGain);
                    float peak=pow(saturate(dot(D,normalize(L+V))),exp2(2+gloss*7));
                    float spot=smoothstep(.5-_GlossSharp,.5+_GlossSharp,peak)*gloss*gloss*_GlossGain;
                    color+=lerp(float3(.62,.60,.64),base*1.25+.12,nmr.b)*spot*ambientKey*lerp(.12,1,band*cast);
                #endif
                float3 extra=0;
                #if defined(_ADDITIONAL_LIGHTS) || USE_CLUSTER_LIGHT_LOOP
                    #if USE_CLUSTER_LIGHT_LOOP
                    UNITY_LOOP for(uint d=0;d<min(URP_FP_DIRECTIONAL_LIGHTS_COUNT,MAX_VISIBLE_LIGHTS);d++)
                        extra+=ExtraLight(GetAdditionalLight(d,i.ws,half4(1,1,1,1),true),N,leaf);
                    #endif
                    uint pixelLightCount=GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(pixelLightCount)
                        extra+=ExtraLight(GetAdditionalLight(lightIndex,i.ws,half4(1,1,1,1),true),N,leaf);
                    LIGHT_LOOP_END
                #endif
                color+=base*extra*_ExtraLightGain;
                float alpha=1;
                #if defined(_GLASS)
                    float3 R=reflect(-V,N);
                    float3 sky=lerp(_GlassHorizon.rgb,_GlassSky.rgb,smoothstep(-.05,.55,R.y));
                    float mirror=lerp(.35,1,pow(1-saturate(dot(N,V)),3))*_GlassGain;
                    float slide=dot(i.ws,normalize(float3(.6,1,.6)))*1.1+dot(R,float3(.7,.4,.7));
                    float2 bar=abs(frac(slide*float2(.37,.37)+float2(0,.16))-.5);
                    float streak=smoothstep(.16,.13,bar.x)+.6*smoothstep(.05,.03,bar.y);
                    color=lerp(color,sky*ambientKey,mirror)+streak*_GlassStreak*_GlassHorizon.rgb*lerp(.5,1,cast);
                    alpha=lerp(_GlassAlpha,1,mirror);
                #endif
                #if defined(_DECAL)
                    alpha=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).a*_BaseColor.a;
                #endif
                color*=exp2(_Exposure);
                #if defined(_EMISSION)
                    color+=SAMPLE_TEXTURE2D(_EmissionMap,sampler_EmissionMap,i.uv).rgb*_EmissionColor.rgb;
                #endif
                return half4(BlendDistanceFog(max(0.0,color),i.pos),alpha);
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
            #pragma shader_feature_local_fragment _ALPHATEST_ON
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
            #pragma shader_feature_local_fragment _ALPHATEST_ON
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
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT
            ENDHLSL
        }
    }
    Fallback Off
}
