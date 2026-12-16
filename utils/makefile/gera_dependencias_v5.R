# ===================================================
# Gera todas as dependências do volume 5

PPO = paste0("datapackages/ppo_", readLines("utils/ano.txt", warn = F), "/data/")

dependencias = c("volume5/data/*.txt",
                 "volume5/jinja2/volume5.py",
                 "volume5/jinja2/anexos.tex.j2",
                 "volume5/jinja2/consolidado.tex.j2",
                 "volume5/jinja2/load_bibliotecas.tex",
                 "volume5/jinja2/volume5.tex.j2",
                 "volume5/jinja2/qdd.tex.j2",
                 paste0(PPO, "classificacao_despesa.csv"),
                 paste0(PPO, "classificacao_fonte.csv"),
                 paste0(PPO, "classificacao_ipu.csv"),
                 paste0(PPO, "classificacao_iag.csv"))


arquivos = paste0(dependencias)
write(arquivos, file = stdout())
