import java.util.ArrayList;
import java.util.List;

public class C09 {
    interface Saida {
        String texto(String referencia);
    }

    static final class SaidaInterna implements Saida {
        public String texto(String referencia) {
            return "Interna: " + referencia;
        }
    }

    static final class SaidaExterna implements Saida {
        public String texto(String referencia) {
            return "Externa: " + referencia;
        }
    }

    static abstract class Operacao {
        private final List<String> historico = new ArrayList<>();
        final String executar(String referencia) {
            if (referencia == null || referencia.isBlank()) {
                throw new IllegalArgumentException("Referência vazia");
            }
            Saida saida;
            if (this instanceof OperacaoInterna) {
                saida = new SaidaInterna();
            } else if (this instanceof OperacaoExterna) {
                saida = new SaidaExterna();
            } else {
                throw new IllegalStateException("Operação desconhecida");
            }
            String texto = saida.texto(referencia);
            historico.add(texto);
            return texto;
        }
        final int total() {
            return historico.size();
        }
    }

    static final class OperacaoInterna extends Operacao { }
    static final class OperacaoExterna extends Operacao { }

    public static void main(String[] args) {
        List<Operacao> operacoes = List.of(new OperacaoInterna(),
                new OperacaoExterna());
        for (Operacao operacao : operacoes) {
            System.out.println(operacao.executar("protocolo-001"));
            System.out.println(operacao.total());
        }
    }
}
