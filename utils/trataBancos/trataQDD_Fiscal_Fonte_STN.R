library(data.table)

ANO_DOC = readLines("utils/ano.txt", warn = F)
df <- fread(paste0("datapackages/ppo_", ANO_DOC, "/data/orcamento_despesa.csv"), encoding = "UTF-8")

base <- copy(df)
names(base) <- toupper(names(base))
df$fonte_cod <- relatorios::is_fonte_stn_desp(base)

fwrite(df, "volume6/data/orcamento_despesa_fonte_stn.csv")
