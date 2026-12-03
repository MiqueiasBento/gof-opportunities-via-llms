import java.util.List;

public class C08 {
    interface Documento {
        void adicionar(String valor);
        String concluir();
    }
    static final class DocumentoTexto implements Documento {
        private final StringBuilder dados = new StringBuilder();
        public void adicionar(String valor) {
            dados.append(valor).append('\n');
        }
        public String concluir() {
            return dados.toString();
        }
    }
    static final class DocumentoTabela implements Documento {
        private final StringBuilder dados = new StringBuilder("valor\n");
        public void adicionar(String valor) {
            dados.append('"').append(valor.replace("\"", "\"\"")).append("\"\n");
        }
        public String concluir() {
            return dados.toString();
        }
    }
    static abstract class Exportacao {
        abstract String titulo();
        final String exportar(List<String> linhas) {
            Documento documento;
            if (this instanceof ExportacaoTexto) documento = new DocumentoTexto();
            else if (this instanceof ExportacaoTabela) documento = new DocumentoTabela();
            else throw new IllegalStateException("Formato não suportado");
            documento.adicionar(titulo());
            for (String linha : linhas) {
                if (!linha.isBlank()) documento.adicionar(linha);
            }
            return documento.concluir();
        }
    }
    static final class ExportacaoTexto extends Exportacao {
        String titulo() {
            return "Relatório de visitas";
        }
    }
    static final class ExportacaoTabela extends Exportacao {
        String titulo() {
            return "Visitas por setor";
        }
    }
    public static void main(String[] args) {
        List<String> linhas = List.of("Entrada: 12", "Sala: 7", "");
        Exportacao texto = new ExportacaoTexto();
        Exportacao tabela = new ExportacaoTabela();
        System.out.print(texto.exportar(linhas));
        System.out.print(tabela.exportar(linhas));
    }
}
