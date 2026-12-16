# ===================================================
# Gera todas as dependências do volume 2

PPO = paste0("datapackages/ppo_", readLines("utils/ano.txt", warn = F), "/data/")

dependencias = c("volume2/data/*.txt",
                 "volume2/jinja2/volume2.py",
                 "volume2/jinja2/anexos.tex.j2",
                 "volume2/jinja2/funfip.tex.j2",
                 "volume2/jinja2/load_bibliotecas.tex",
                 "volume2/jinja2/tabela1.tex.j2",
                 "volume2/jinja2/tabela2.tex.j2",
                 "volume2/jinja2/tabela3.tex.j2",
                 "volume2/jinja2/tabela4.tex.j2",
                 "volume2/jinja2/tabela5.tex.j2",
                 "volume2/jinja2/volume2.tex.j2",
                 paste0(PPO, "classificacao_despesa.csv"),
                 paste0(PPO, "classificacao_fonte.csv"),
                 paste0(PPO, "classificacao_ipu.csv"),
                 paste0(PPO, "classificacao_iag.csv"))

arquivos = paste0(dependencias)
write(arquivos, file = stdout())
