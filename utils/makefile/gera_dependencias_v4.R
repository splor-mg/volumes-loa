# ===================================================
# Gera todas as dependências do volume 4

PPO = paste0("datapackages/ppo_", readLines("utils/ano.txt", warn = F), "/data/")

dependencias = c("volume4/data/*.txt",
                 "volume4/jinja2/volume4.py",
                 "volume4/jinja2/anexo.tex.j2",
                 "volume4/jinja2/load_bibliotecas.tex",
                 "volume4/jinja2/tabela1.tex.j2",
                 "volume4/jinja2/tabela2.tex.j2",
                 "volume4/jinja2/volume4.tex.j2",
                 paste0(PPO, "classificacao_municipio.csv"))

arquivos = paste0(dependencias)
write(arquivos, file = stdout())
