# ===================================================
# Gera todas as dependências do volume 6

PPO = paste0("datapackages/ppo_", readLines("utils/ano.txt", warn = F), "/data/")

dependencias = c("volume6/data/QUADRO_DETALHAMENTO_DESPESA_porUO.txt",
                 "volume6/data/receita_fonte_stn.txt",
                 "volume6/jinja2/volume6.py",
                 "volume6/jinja2/anexos.tex.j2",
                 "volume6/jinja2/receita.tex.j2",
                 "volume6/jinja2/load_bibliotecas.tex",
                 "volume6/jinja2/volume6.tex.j2",
                 "volume6/jinja2/qdd.tex.j2",
                 paste0(PPO, "classificacao_despesa.csv"),
                 paste0(PPO, "classificacao_ipu.csv"),
                 paste0(PPO, "classificacao_iag.csv"),
                 "datapackages/fonte_stn/data/fonte_stn.csv")


arquivos = paste0(dependencias)
write(arquivos, file = stdout())
