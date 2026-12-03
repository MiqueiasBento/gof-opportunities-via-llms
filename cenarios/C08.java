import java.util.ArrayList;
import java.util.List;

public class C08 {
    interface Saida {
        String texto(String referencia);
    }

    static final class SaidaDigital implements Saida {
        public String texto(String referencia) {
            return "Digital: " + referencia;
        }
    }

    static final class SaidaBalcao implements Saida {
        public String texto(String referencia) {
            return "Balcao: " + referencia;
        }
    }

    static abstract class Operacao {
        private final List<String> historico = new ArrayList<>();
        final String executar(String referencia) {
            if (referencia == null || referencia.isBlank()) {
                throw new IllegalArgumentException("Referência vazia");
            }
            Saida saida;
            if (this instanceof OperacaoDigital) {
                saida = new SaidaDigital();
            } else if (this instanceof OperacaoBalcao) {
                saida = new SaidaBalcao();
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

    static final class OperacaoDigital extends Operacao { }
    static final class OperacaoBalcao extends Operacao { }

    public static void main(String[] args) {
        List<Operacao> operacoes = List.of(new OperacaoDigital(),
                new OperacaoBalcao());
        for (Operacao operacao : operacoes) {
            System.out.println(operacao.executar("reserva-001"));
            System.out.println(operacao.total());
        }
    }
}
