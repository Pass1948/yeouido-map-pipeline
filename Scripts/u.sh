# bash u.sh file.cs [timeout]
unity command script eval --file C:/Users/user/Documents/YeouidoMap_Work/Scripts/$1 --timeout ${2:-110} --project-path C:/Users/user/ModelShaderTestProject 2>&1 | tail -n +2 | cut -c1-${3:-2500}
