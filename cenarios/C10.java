import java.util.ArrayList;
import java.util.List;

public class C10 {
    interface Saida {
        String texto(String referencia);
    }

    static final class SaidaLoja implements Saida {
        public String texto(String referencia) {
            return "Loja: " + referencia;
        }
    }

    static final class SaidaParceiro implements Saida {
        public String texto(String referencia) {
            return "Parceiro: " + referencia;
        }
    }

    static abstract class Operacao {
        private final List<String> historico = new ArrayList<>();
        final String executar(String referencia) {
            if (referencia == null || referencia.isBlank()) {
                throw new IllegalArgumentException("Referência vazia");
            }
            Saida saida;
            if (this instanceof OperacaoLoja) {
                saida = new SaidaLoja();
            } else if (this instanceof OperacaoParceiro) {
                saida = new SaidaParceiro();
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

    static final class OperacaoLoja extends Operacao { }
    static final class OperacaoParceiro extends Operacao { }

    public static void main(String[] args) {
        List<Operacao> operacoes = List.of(new OperacaoLoja(),
                new OperacaoParceiro());
        for (Operacao operacao : operacoes) {
            System.out.println(operacao.executar("pedido-001"));
            System.out.println(operacao.total());
        }
    }
}
